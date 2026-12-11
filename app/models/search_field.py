import json
from app.models.database import Database


class SearchField:
    """検索フィールド定義管理"""

    @staticmethod
    def get_all_fields(active_only=True):
        """
        全検索フィールド定義を取得

        Args:
            active_only (bool): 有効なフィールドのみ取得

        Returns:
            list: 検索フィールド定義のリスト
        """
        sql = """
            SELECT *
            FROM GENREPORT.SEARCH_FIELD_DEFINITION
            WHERE 1=1
        """

        if active_only:
            sql += " AND IS_ACTIVE = 'Y'"

        sql += " ORDER BY FIELD_ORDER, FIELD_ID"

        _, rows = Database.execute_query(sql)
        return [SearchField._parse_field_def(row) for row in rows]

    @staticmethod
    def get_field_by_id(field_id):
        """
        検索フィールド定義を1件取得

        Args:
            field_id (str): フィールドID

        Returns:
            dict: フィールド定義、存在しない場合はNone
        """
        sql = """
            SELECT *
            FROM GENREPORT.SEARCH_FIELD_DEFINITION
            WHERE FIELD_ID = :field_id
        """

        params = {"field_id": field_id}
        row = Database.execute_one(sql, params)

        return SearchField._parse_field_def(row) if row else None

    @staticmethod
    def get_fields_by_ids(field_ids):
        """
        複数の検索フィールド定義を取得

        Args:
            field_ids (list): フィールドIDのリスト

        Returns:
            list: フィールド定義のリスト（field_idsの順序を保持）
        """
        if not field_ids:
            return []

        # IN句用のプレースホルダー生成
        placeholders = ",".join([f":field_id_{i}" for i in range(len(field_ids))])
        sql = f"""
            SELECT *
            FROM GENREPORT.SEARCH_FIELD_DEFINITION
            WHERE FIELD_ID IN ({placeholders})
            AND IS_ACTIVE = 'Y'
        """

        # パラメータ準備
        params = {f"field_id_{i}": field_id for i, field_id in enumerate(field_ids)}

        _, rows = Database.execute_query(sql, params)

        # 取得結果を辞書化
        field_map = {row["field_id"]: SearchField._parse_field_def(row) for row in rows}

        # 元の順序を保持して返す
        return [field_map[field_id] for field_id in field_ids if field_id in field_map]

    @staticmethod
    def get_dynamic_options(field_id, user_context):
        """
        動的プルダウンの選択肢を取得

        Args:
            field_id (str): フィールドID
            user_context (dict): ユーザーコンテキスト（user_cd, shozoku, shozoku_name, department_main）

        Returns:
            list: 選択肢のリスト [{"value": "...", "label": "..."}, ...]
        """
        field = SearchField.get_field_by_id(field_id)

        if not field or field["field_type"] != "dynamic_select":
            return []

        if not field.get("dynamic_sql"):
            return []

        # 動的SQLを実行
        try:
            # SQLに含まれるバインド変数を抽出
            import re
            sql_text = field["dynamic_sql"]
            bind_vars = re.findall(r':(\w+)', sql_text)

            # 実際に使用されているバインド変数のみをparamsに含める
            params = {}
            if user_context:
                for var in bind_vars:
                    if var in user_context:
                        params[var] = user_context[var]

            _, rows = Database.execute_query(sql_text, params)
            return [{"value": str(row["value"]), "label": str(row["label"])} for row in rows]
        except Exception as e:
            import traceback
            print(f"Error executing dynamic SQL for field {field_id}: {e}")
            print(f"SQL: {field['dynamic_sql']}")
            print(f"Params: {user_context}")
            print(traceback.format_exc())
            return []

    @staticmethod
    def _parse_field_def(row):
        """
        フィールド定義のJSON項目をパース

        Args:
            row (dict): DBから取得した行

        Returns:
            dict: パース済みのフィールド定義
        """
        if not row:
            return None

        # JSON項目をパース
        if row.get("static_options"):
            try:
                row["static_options"] = json.loads(row["static_options"])
            except json.JSONDecodeError:
                row["static_options"] = []
        else:
            row["static_options"] = []

        return row

    @staticmethod
    def create_field(field_data):
        """
        検索フィールド定義を新規作成

        Args:
            field_data (dict): フィールド定義データ

        Returns:
            int: 作成した行数
        """
        sql = """
            INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
                FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER,
                PLACEHOLDER, REQUIRED, DEFAULT_VALUE,
                STATIC_OPTIONS, DYNAMIC_SQL,
                VALIDATION_RULE, MIN_LENGTH, MAX_LENGTH, MIN_VALUE, MAX_VALUE,
                HELP_TEXT,
                IS_ACTIVE,
                CREATED_BY, CREATED_AT, UPDATED_BY, UPDATED_AT
            ) VALUES (
                :field_id, :field_label, :field_type, :field_order,
                :placeholder, :required, :default_value,
                :static_options, :dynamic_sql,
                :validation_rule, :min_length, :max_length, :min_value, :max_value,
                :help_text,
                :is_active,
                :created_by, SYSDATE, :updated_by, SYSDATE
            )
        """

        params = SearchField._prepare_params(field_data)
        return Database.execute_update(sql, params)

    @staticmethod
    def update_field(field_id, field_data):
        """
        検索フィールド定義を更新

        Args:
            field_id (str): フィールドID
            field_data (dict): フィールド定義データ

        Returns:
            int: 更新した行数
        """
        sql = """
            UPDATE GENREPORT.SEARCH_FIELD_DEFINITION
            SET
                FIELD_LABEL = :field_label,
                FIELD_TYPE = :field_type,
                FIELD_ORDER = :field_order,
                PLACEHOLDER = :placeholder,
                REQUIRED = :required,
                DEFAULT_VALUE = :default_value,
                STATIC_OPTIONS = :static_options,
                DYNAMIC_SQL = :dynamic_sql,
                VALIDATION_RULE = :validation_rule,
                MIN_LENGTH = :min_length,
                MAX_LENGTH = :max_length,
                MIN_VALUE = :min_value,
                MAX_VALUE = :max_value,
                HELP_TEXT = :help_text,
                IS_ACTIVE = :is_active,
                UPDATED_BY = :updated_by,
                UPDATED_AT = SYSDATE
            WHERE FIELD_ID = :field_id
        """

        params = SearchField._prepare_params(field_data)
        params["field_id"] = field_id
        return Database.execute_update(sql, params)

    @staticmethod
    def delete_field(field_id):
        """
        検索フィールド定義を削除（論理削除）

        Args:
            field_id (str): フィールドID

        Returns:
            int: 削除した行数
        """
        sql = """
            UPDATE GENREPORT.SEARCH_FIELD_DEFINITION
            SET IS_ACTIVE = 'N', UPDATED_AT = SYSDATE
            WHERE FIELD_ID = :field_id
        """

        params = {"field_id": field_id}
        return Database.execute_update(sql, params)

    @staticmethod
    def _prepare_params(field_data):
        """
        フィールド定義データをDB格納用に変換

        Args:
            field_data (dict): フィールド定義データ

        Returns:
            dict: DB用パラメータ
        """
        params = field_data.copy()

        # JSON項目を文字列化
        if isinstance(params.get("static_options"), list):
            params["static_options"] = json.dumps(
                params["static_options"], ensure_ascii=False
            )
        elif params.get("static_options") is None:
            params["static_options"] = None

        # デフォルト値設定
        params.setdefault("field_order", 0)
        params.setdefault("required", "N")
        params.setdefault("is_active", "Y")

        return params
