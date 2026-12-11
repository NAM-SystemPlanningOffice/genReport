import json
from app.models.database import Database
from app.models.search_field import SearchField


class Report:
    """レポート定義管理"""

    @staticmethod
    def get_all_reports(is_admin=False):
        """
        全レポート定義を取得

        Args:
            is_admin (bool): 管理者フラグ

        Returns:
            list: レポート定義のリスト
        """
        if is_admin:
            # 管理者は開発中も含めて全て取得
            sql = """
                SELECT *
                FROM GENREPORT.REPORT_DEFINITION
                WHERE IS_ACTIVE = 'Y'
                ORDER BY CATEGORY, DISPLAY_ORDER, REPORT_ID
            """
        else:
            # 一般ユーザーは開発中を除外
            sql = """
                SELECT *
                FROM GENREPORT.REPORT_DEFINITION
                WHERE IS_ACTIVE = 'Y'
                AND IS_DEVELOPMENT = 'N'
                ORDER BY CATEGORY, DISPLAY_ORDER, REPORT_ID
            """

        _, rows = Database.execute_query(sql)
        return [Report._parse_report_def(row) for row in rows]

    @staticmethod
    def get_report_by_id(report_id):
        """
        レポート定義を1件取得

        Args:
            report_id (str): レポートID

        Returns:
            dict: レポート定義、存在しない場合はNone
        """
        sql = """
            SELECT *
            FROM GENREPORT.REPORT_DEFINITION
            WHERE REPORT_ID = :report_id
        """

        params = {"report_id": report_id}
        row = Database.execute_one(sql, params)

        return Report._parse_report_def(row) if row else None

    @staticmethod
    def get_search_fields(report_id, user_context=None):
        """
        レポートの検索フィールド定義を取得

        Args:
            report_id (str): レポートID
            user_context (dict): ユーザーコンテキスト（動的プルダウン用）

        Returns:
            list: 検索フィールド定義のリスト
        """
        report = Report.get_report_by_id(report_id)
        if not report or not report.get("search_field_ids"):
            return []

        field_ids = report["search_field_ids"]
        fields = SearchField.get_fields_by_ids(field_ids)

        # 動的プルダウンの選択肢を取得
        if user_context:
            for field in fields:
                if field["field_type"] == "dynamic_select":
                    field["options"] = SearchField.get_dynamic_options(
                        field["field_id"], user_context
                    )
                elif field["field_type"] == "select":
                    field["options"] = field.get("static_options", [])

        return fields

    @staticmethod
    def _parse_report_def(row):
        """
        レポート定義のJSON項目をパース

        Args:
            row (dict): DBから取得した行

        Returns:
            dict: パース済みのレポート定義
        """
        if not row:
            return None

        # SEARCH_ITEMS をフィールドIDリストに変換
        if row.get("search_items"):
            # カンマ区切りの文字列をリストに変換
            row["search_field_ids"] = [
                field_id.strip() for field_id in row["search_items"].split(",")
            ]
        else:
            row["search_field_ids"] = []

        if row.get("result_columns"):
            row["result_columns"] = json.loads(row["result_columns"])
        else:
            row["result_columns"] = None

        if row.get("detail_columns"):
            row["detail_columns"] = json.loads(row["detail_columns"])
        else:
            row["detail_columns"] = None

        if row.get("allowed_shozoku"):
            row["allowed_shozoku"] = json.loads(row["allowed_shozoku"])
        else:
            row["allowed_shozoku"] = []

        if row.get("allowed_users"):
            row["allowed_users"] = json.loads(row["allowed_users"])
        else:
            row["allowed_users"] = []

        # DETAIL_KEY_COLUMNS をリストに変換
        if row.get("detail_key_columns"):
            row["detail_key_columns"] = [
                key.strip() for key in row["detail_key_columns"].split(",")
            ]
        else:
            row["detail_key_columns"] = []

        # EXCEL_FORM_COLUMNS（申請書の変更検知対象列）をリストに変換
        if row.get("excel_form_columns"):
            row["excel_form_columns"] = [
                c.strip() for c in row["excel_form_columns"].split(",") if c.strip()
            ]
        else:
            row["excel_form_columns"] = []

        return row

    @staticmethod
    def create_report(report_data):
        """
        レポート定義を新規作成

        Args:
            report_data (dict): レポート定義データ

        Returns:
            int: 作成した行数
        """
        sql = """
            INSERT INTO GENREPORT.REPORT_DEFINITION (
                REPORT_ID, REPORT_NAME, REPORT_DESCRIPTION, CATEGORY,
                SEARCH_DESCRIPTION, SEARCH_ITEMS, SEARCH_SQL, RESULT_COLUMNS,
                HAS_DETAIL, DETAIL_KEY_COLUMNS, DETAIL_SQL, DETAIL_COLUMNS,
                EXCEL_ENABLED, EXCEL_FILENAME, EXCEL_SHEET_NAME, EXCEL_FORM_COLUMNS,
                ACCESS_CONTROL, ALLOWED_SHOZOKU, ALLOWED_USERS,
                DISPLAY_ORDER, IS_ACTIVE, IS_DEVELOPMENT,
                CREATED_BY, CREATED_AT, UPDATED_BY, UPDATED_AT
            ) VALUES (
                :report_id, :report_name, :report_description, :category,
                :search_description, :search_items, :search_sql, :result_columns,
                :has_detail, :detail_key_columns, :detail_sql, :detail_columns,
                :excel_enabled, :excel_filename, :excel_sheet_name, :excel_form_columns,
                :access_control, :allowed_shozoku, :allowed_users,
                :display_order, :is_active, :is_development,
                :created_by, SYSDATE, :updated_by, SYSDATE
            )
        """

        params = Report._prepare_params(report_data)
        return Database.execute_update(sql, params)

    @staticmethod
    def update_report(report_id, report_data):
        """
        レポート定義を更新

        Args:
            report_id (str): レポートID
            report_data (dict): レポート定義データ

        Returns:
            int: 更新した行数
        """
        sql = """
            UPDATE GENREPORT.REPORT_DEFINITION
            SET
                REPORT_NAME = :report_name,
                REPORT_DESCRIPTION = :report_description,
                CATEGORY = :category,
                SEARCH_DESCRIPTION = :search_description,
                SEARCH_ITEMS = :search_items,
                SEARCH_SQL = :search_sql,
                RESULT_COLUMNS = :result_columns,
                HAS_DETAIL = :has_detail,
                DETAIL_KEY_COLUMNS = :detail_key_columns,
                DETAIL_SQL = :detail_sql,
                DETAIL_COLUMNS = :detail_columns,
                EXCEL_ENABLED = :excel_enabled,
                EXCEL_FILENAME = :excel_filename,
                EXCEL_SHEET_NAME = :excel_sheet_name,
                EXCEL_FORM_COLUMNS = :excel_form_columns,
                ACCESS_CONTROL = :access_control,
                ALLOWED_SHOZOKU = :allowed_shozoku,
                ALLOWED_USERS = :allowed_users,
                DISPLAY_ORDER = :display_order,
                IS_ACTIVE = :is_active,
                IS_DEVELOPMENT = :is_development,
                UPDATED_BY = :updated_by,
                UPDATED_AT = SYSDATE
            WHERE REPORT_ID = :report_id
        """

        params = Report._prepare_params(report_data)
        params["report_id"] = report_id
        return Database.execute_update(sql, params)

    @staticmethod
    def delete_report(report_id):
        """
        レポート定義を削除（論理削除）

        Args:
            report_id (str): レポートID

        Returns:
            int: 削除した行数
        """
        sql = """
            UPDATE GENREPORT.REPORT_DEFINITION
            SET IS_ACTIVE = 'N', UPDATED_AT = SYSDATE
            WHERE REPORT_ID = :report_id
        """

        params = {"report_id": report_id}
        return Database.execute_update(sql, params)

    @staticmethod
    def _prepare_params(report_data):
        """
        レポート定義データをDB格納用に変換

        Args:
            report_data (dict): レポート定義データ

        Returns:
            dict: DB用パラメータ
        """
        params = report_data.copy()

        # JSON項目を文字列化
        if isinstance(params.get("search_items"), (list, dict)):
            params["search_items"] = json.dumps(
                params["search_items"], ensure_ascii=False
            )

        if isinstance(params.get("result_columns"), (list, dict)):
            params["result_columns"] = json.dumps(
                params["result_columns"], ensure_ascii=False
            )
        elif params.get("result_columns") is None:
            params["result_columns"] = None

        if isinstance(params.get("detail_columns"), (list, dict)):
            params["detail_columns"] = json.dumps(
                params["detail_columns"], ensure_ascii=False
            )
        elif params.get("detail_columns") is None:
            params["detail_columns"] = None

        if isinstance(params.get("allowed_shozoku"), list):
            params["allowed_shozoku"] = json.dumps(
                params["allowed_shozoku"], ensure_ascii=False
            )

        if isinstance(params.get("allowed_users"), list):
            params["allowed_users"] = json.dumps(
                params["allowed_users"], ensure_ascii=False
            )

        # DETAIL_KEY_COLUMNS をカンマ区切りに変換
        if isinstance(params.get("detail_key_columns"), list):
            params["detail_key_columns"] = ",".join(params["detail_key_columns"])

        # EXCEL_FORM_COLUMNS: リストならカンマ区切り、未指定はNone
        if isinstance(params.get("excel_form_columns"), list):
            params["excel_form_columns"] = ",".join(params["excel_form_columns"])
        params.setdefault("excel_form_columns", None)

        return params
