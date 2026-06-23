import oracledb
from flask import current_app, g


class Database:
    """Oracle DB接続管理クラス（thin mode固定）"""

    @staticmethod
    def get_connection():
        """
        DB接続を取得（リクエストごとにg.db_connectionに保持）

        Returns:
            oracledb.Connection: DB接続オブジェクト
        """
        if "db_connection" not in g:
            try:
                g.db_connection = oracledb.connect(
                    user=current_app.config["ORACLE_USER"],
                    password=current_app.config["ORACLE_PASSWORD"],
                    dsn=current_app.config["ORACLE_DSN"],
                )
            except oracledb.Error as e:
                current_app.logger.error(f"DB接続エラー: {e}")
                raise

        return g.db_connection

    @staticmethod
    def close_connection(exception=None):
        """
        DB接続をクローズ（リクエスト終了時に自動実行）

        Args:
            exception: 例外オブジェクト（あれば）
        """
        db_connection = g.pop("db_connection", None)

        if db_connection is not None:
            try:
                if exception is None:
                    db_connection.commit()
                else:
                    db_connection.rollback()
            except oracledb.Error as e:
                current_app.logger.error(f"DB切断エラー: {e}")
            finally:
                db_connection.close()

    @staticmethod
    def execute_query(sql, params=None):
        """
        SELECT文を実行してすべての結果を取得

        Args:
            sql (str): SQL文
            params (dict): バインド変数の辞書

        Returns:
            tuple: (columns, rows)
                columns: [{"name": "col1", "label": "col1"}, ...]
                rows: [{"col1": "value1", ...}, ...]
        """
        connection = Database.get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(sql, params or {})

            # カラム情報取得（カラム名を小文字に変換）
            columns = [
                {"name": desc[0].lower(), "label": desc[0]} for desc in cursor.description
            ]

            # データ取得（辞書形式、キーは小文字）
            rows = []
            for row in cursor:
                row_dict = {}
                for idx, col in enumerate(columns):
                    value = row[idx]
                    # CLOBを文字列に変換
                    if hasattr(value, 'read'):
                        value = value.read()
                    row_dict[col["name"]] = value
                rows.append(row_dict)

            return columns, rows

        except oracledb.Error as e:
            current_app.logger.error(f"SQL実行エラー: {sql}, パラメータ: {params}, エラー: {e}")
            raise
        finally:
            cursor.close()

    @staticmethod
    def execute_one(sql, params=None):
        """
        SELECT文を実行して1行だけ取得

        Args:
            sql (str): SQL文
            params (dict): バインド変数の辞書

        Returns:
            dict: 1行分のデータ（辞書形式）、データがない場合はNone
        """
        connection = Database.get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(sql, params or {})
            row = cursor.fetchone()

            if row is None:
                return None

            # カラム名と値を辞書化（カラム名を小文字に変換）
            result = {}
            for idx, desc in enumerate(cursor.description):
                value = row[idx]
                # CLOBを文字列に変換
                if hasattr(value, 'read'):
                    value = value.read()
                result[desc[0].lower()] = value

            return result

        except oracledb.Error as e:
            current_app.logger.error(f"SQL実行エラー: {sql}, パラメータ: {params}, エラー: {e}")
            raise
        finally:
            cursor.close()

    @staticmethod
    def execute_update(sql, params=None):
        """
        INSERT/UPDATE/DELETE文を実行

        Args:
            sql (str): SQL文
            params (dict): バインド変数の辞書

        Returns:
            int: 影響を受けた行数
        """
        connection = Database.get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(sql, params or {})
            return cursor.rowcount

        except oracledb.Error as e:
            current_app.logger.error(f"SQL実行エラー: {sql}, パラメータ: {params}, エラー: {e}")
            raise
        finally:
            cursor.close()
