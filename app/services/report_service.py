from app.models.report import Report
from app.models.database import Database
from app.models.search_field import SearchField


class ReportService:
    """レポート実行サービス"""

    @staticmethod
    def execute_search(report_id, search_params, user_info):
        """
        検索SQLを実行

        Args:
            report_id (str): レポートID
            search_params (dict): 検索パラメータ
            user_info (dict): ユーザー情報

        Returns:
            tuple: (columns, rows)
                columns: カラム定義のリスト
                rows: データのリスト
        """
        # レポート定義取得
        report_def = Report.get_report_by_id(report_id)
        if not report_def:
            raise ValueError(f"レポートが見つかりません: {report_id}")

        # SQLとパラメータ準備
        sql = report_def["search_sql"]
        params = ReportService._prepare_params(search_params, user_info, sql)

        # SQL実行
        db_columns, rows = Database.execute_query(sql, params)

        # カラム定義の決定
        if report_def["result_columns"]:
            # JSON定義がある場合は使用
            columns = report_def["result_columns"]
        else:
            # JSON定義がない場合はDB結果から自動取得
            columns = db_columns

        return columns, rows

    @staticmethod
    def execute_detail(report_id, key_params, user_info):
        """
        詳細SQLを実行

        Args:
            report_id (str): レポートID
            key_params (dict): キーパラメータ
            user_info (dict): ユーザー情報

        Returns:
            tuple: (columns, rows)
                columns: カラム定義のリスト
                rows: データのリスト
        """
        # レポート定義取得
        report_def = Report.get_report_by_id(report_id)
        if not report_def:
            raise ValueError(f"レポートが見つかりません: {report_id}")

        if report_def["has_detail"] != "Y":
            raise ValueError(f"このレポートに詳細画面はありません: {report_id}")

        # SQLとパラメータ準備
        sql = report_def["detail_sql"]
        params = ReportService._prepare_params(key_params, user_info, sql)

        # SQL実行
        db_columns, rows = Database.execute_query(sql, params)

        # カラム定義の決定
        if report_def["detail_columns"]:
            # JSON定義がある場合は使用
            columns = report_def["detail_columns"]
        else:
            # JSON定義がない場合はDB結果から自動取得
            columns = db_columns

        return columns, rows

    @staticmethod
    def _prepare_params(search_params, user_info, sql):
        """
        SQLパラメータを準備（システム自動付与含む）

        Args:
            search_params (dict): 検索パラメータ
            user_info (dict): ユーザー情報
            sql (str): 実行するSQL

        Returns:
            dict: SQL用パラメータ
        """
        params = search_params.copy()

        # システム自動付与パラメータ（SQLで使用されている場合のみ追加）
        if ":current_user_id" in sql:
            params["current_user_id"] = user_info.get("user_cd")
        if ":current_shozoku" in sql:
            params["current_shozoku"] = user_info.get("shozoku")

        # 空文字列をNoneに変換（OR :param IS NULL が動作するように）
        for key, value in params.items():
            if value == "":
                params[key] = None

        return params

    @staticmethod
    def validate_search_params(report_def, search_params):
        """
        検索パラメータのバリデーション

        Args:
            report_def (dict): レポート定義
            search_params (dict): 検索パラメータ

        Returns:
            list: エラーメッセージのリスト（エラーがない場合は空）
        """
        errors = []
        field_ids = report_def.get("search_field_ids", [])

        if not field_ids:
            return errors

        # フィールド定義を取得
        fields = SearchField.get_fields_by_ids(field_ids)

        for field in fields:
            field_id = field["field_id"]
            value = search_params.get(field_id)
            label = field.get("field_label", field_id)
            required = field.get("required", "0") == "Y"

            # 必須チェック
            if required and not value:
                errors.append(f"{label} は必須入力です")

            # 型チェック
            if value:
                field_type = field.get("field_type", "text")

                if field_type == "number":
                    try:
                        float(value)
                    except (ValueError, TypeError):
                        errors.append(f"{label} は数値を入力してください")

                    # 最小値・最大値チェック
                    if field.get("min_value") is not None:
                        try:
                            if float(value) < field["min_value"]:
                                errors.append(
                                    f"{label} は {field['min_value']} 以上を入力してください"
                                )
                        except (ValueError, TypeError):
                            pass

                    if field.get("max_value") is not None:
                        try:
                            if float(value) > field["max_value"]:
                                errors.append(
                                    f"{label} は {field['max_value']} 以下を入力してください"
                                )
                        except (ValueError, TypeError):
                            pass

                elif field_type == "date":
                    # 日付形式チェック（YYYY-MM-DD）
                    from datetime import datetime

                    try:
                        datetime.strptime(value, "%Y-%m-%d")
                    except ValueError:
                        errors.append(f"{label} は YYYY-MM-DD 形式で入力してください")

                # 文字列長チェック
                if field_type in ["text", "textarea"]:
                    if field.get("min_length") is not None:
                        if len(value) < field["min_length"]:
                            errors.append(
                                f"{label} は {field['min_length']} 文字以上を入力してください"
                            )

                    if field.get("max_length") is not None:
                        if len(value) > field["max_length"]:
                            errors.append(
                                f"{label} は {field['max_length']} 文字以内で入力してください"
                            )

                # 正規表現バリデーション
                validation_rule = field.get("validation_rule")
                # validation_ruleが有効な値の場合のみチェック（None, 空文字, 文字列'None'を除外）
                if validation_rule and validation_rule not in [None, "", "None"]:
                    import re

                    if not re.match(validation_rule, value):
                        errors.append(f"{label} の形式が正しくありません")

        return errors

    @staticmethod
    def test_sql(sql, params=None):
        """
        SQLの動作確認（管理画面用）

        Args:
            sql (str): SQL文
            params (dict): パラメータ

        Returns:
            tuple: (success, result_or_error)
                success: 成功したらTrue
                result_or_error: 成功時は(columns, rows)、失敗時はエラーメッセージ
        """
        try:
            columns, rows = Database.execute_query(sql, params or {})
            return True, (columns, rows)
        except Exception as e:
            return False, str(e)
