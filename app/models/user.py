from app.models.database import Database


class User:
    """ユーザー情報管理"""

    @staticmethod
    def get_user_shozoku_list(user_cd):
        """
        ユーザーの所属一覧を取得
        法務部兼務(shozoku='2310000' AND department_main=0)は除外

        Args:
            user_cd (str): ユーザーID

        Returns:
            list: 所属情報のリスト
                [
                    {
                        "user_cd": "U001",
                        "user_name": "山田太郎",
                        "shozoku": "1100000",
                        "shozoku_name": "総務部",
                        "department_main": 1
                    },
                    ...
                ]
        """
        sql = """
            SELECT user_cd, user_name, shozoku, shozoku_name, department_main
            FROM nam_user_admin.e_imdb2_users
            WHERE NOT (shozoku='2310000' AND department_main=0)
            AND user_cd = :current_user_id
            ORDER BY department_main DESC, shozoku
        """

        params = {"current_user_id": user_cd}

        _, rows = Database.execute_query(sql, params)
        return rows

    @staticmethod
    def get_user_info(user_cd, shozoku=None):
        """
        ユーザー情報を1件取得

        Args:
            user_cd (str): ユーザーID
            shozoku (str, optional): 所属コード（指定時はその所属のみ）

        Returns:
            dict: ユーザー情報、存在しない場合はNone
        """
        if shozoku:
            sql = """
                SELECT user_cd, user_name, shozoku, shozoku_name, department_main
                FROM nam_user_admin.e_imdb2_users
                WHERE NOT (shozoku='2310000' AND department_main=0)
                AND user_cd = :current_user_id
                AND shozoku = :shozoku
            """
            params = {"current_user_id": user_cd, "shozoku": shozoku}
        else:
            sql = """
                SELECT user_cd, user_name, shozoku, shozoku_name, department_main
                FROM nam_user_admin.e_imdb2_users
                WHERE NOT (shozoku='2310000' AND department_main=0)
                AND user_cd = :current_user_id
                AND ROWNUM = 1
                ORDER BY department_main DESC
            """
            params = {"current_user_id": user_cd}

        return Database.execute_one(sql, params)

    @staticmethod
    def get_admin_user_info(user_cd):
        """
        ADMIN_USERS に有効登録されたユーザーの情報を取得
        (e_imdb2_users に存在しない管理者のログイン用)

        Returns:
            dict | None: {"user_cd", "user_name"}。管理者でなければNone
        """
        sql = """
            SELECT user_id, user_name
            FROM GENREPORT.ADMIN_USERS
            WHERE user_id = :user_id
            AND IS_ACTIVE = 'Y'
        """
        row = Database.execute_one(sql, {"user_id": user_cd})
        if not row:
            return None
        return {"user_cd": row["user_id"], "user_name": row.get("user_name") or row["user_id"]}

    @staticmethod
    def is_admin_user(user_cd):
        """
        管理者かどうか判定

        Args:
            user_cd (str): ユーザーID

        Returns:
            bool: 管理者の場合True
        """
        sql = """
            SELECT COUNT(*) AS cnt
            FROM GENREPORT.ADMIN_USERS
            WHERE user_id = :user_id
            AND IS_ACTIVE = 'Y'
        """

        params = {"user_id": user_cd}
        result = Database.execute_one(sql, params)

        return result and result.get("cnt", 0) > 0
