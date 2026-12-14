from flask import current_app, request, session
from app.models.user import User

# App Service認証(Easy Auth)がEntra IDログイン後に付与するヘッダー（UPN）
PRINCIPAL_NAME_HEADER = "X-MS-CLIENT-PRINCIPAL-NAME"


class UserService:
    """ユーザー情報管理サービス"""

    @staticmethod
    def get_authenticated_user_cd():
        """
        認証済みユーザーのID(user_cd)を取得

        - App Service: Easy Authが付与するUPN(例: taro.yamada@example.com)の
          '@'より前をuser_cdとする
        - ローカル検証: 環境変数 DEV_USER_ID（本番環境(production)では無効）

        Returns:
            str | None: user_cd。特定できない場合はNone
        """
        principal = request.headers.get(PRINCIPAL_NAME_HEADER)
        if principal:
            return principal.split("@", 1)[0]

        if current_app.config.get("FLASK_ENV") != "production":
            return current_app.config.get("DEV_USER_ID") or None

        return None

    @staticmethod
    def get_current_user():
        """
        セッションから現在のユーザー情報を取得

        Returns:
            dict: ユーザー情報
                {
                    "user_cd": "U001",
                    "user_name": "山田太郎",
                    "shozoku": "1100000",
                    "shozoku_name": "総務部",
                    "department_main": 1,
                    "is_admin": False
                }
        """
        return session.get("user_info")

    @staticmethod
    def set_current_user(user_cd, shozoku=None):
        """
        ユーザー情報をセッションに保存

        Args:
            user_cd (str): ユーザーID
            shozoku (str, optional): 選択した所属コード

        Returns:
            dict: 保存したユーザー情報
        """
        # ユーザー情報取得
        user_info = User.get_user_info(user_cd, shozoku)

        if not user_info:
            return None

        # 管理者フラグを追加
        user_info["is_admin"] = User.is_admin_user(user_cd)

        # セッションに保存
        session["user_info"] = user_info
        session["user_cd"] = user_cd

        return user_info

    @staticmethod
    def set_admin_only_user(user_cd):
        """
        e_imdb2_users に存在しない管理者(ADMIN_USERS登録)のユーザー情報をセッションに保存
        所属情報は持たない。

        Returns:
            dict | None: 保存したユーザー情報。管理者でなければNone
        """
        admin = User.get_admin_user_info(user_cd)
        if not admin:
            return None

        user_info = {
            "user_cd": admin["user_cd"],
            "user_name": admin["user_name"],
            "shozoku": None,
            "shozoku_name": "所属なし",
            "department_main": None,
            "is_admin": True,
        }
        session["user_info"] = user_info
        session["user_cd"] = user_cd
        return user_info

    @staticmethod
    def get_shozoku_list(user_cd):
        """
        ユーザーの選択可能な所属一覧を取得

        Args:
            user_cd (str): ユーザーID

        Returns:
            list: 所属情報のリスト
        """
        return User.get_user_shozoku_list(user_cd)

    @staticmethod
    def switch_shozoku(shozoku):
        """
        所属を切り替え

        Args:
            shozoku (str): 切り替え先の所属コード

        Returns:
            bool: 成功したらTrue
        """
        user_cd = session.get("user_cd")
        if not user_cd:
            return False

        # 新しい所属でユーザー情報を再取得
        user_info = UserService.set_current_user(user_cd, shozoku)

        return user_info is not None

    @staticmethod
    def is_logged_in():
        """
        ログイン済みかどうか判定

        Returns:
            bool: ログイン済みの場合True
        """
        return "user_info" in session and session["user_info"] is not None

    @staticmethod
    def logout():
        """ログアウト処理"""
        session.clear()
