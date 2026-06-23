import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """アプリケーション設定"""

    # Flask設定
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")

    # Oracle DB接続設定（thin mode固定）
    ORACLE_DSN = os.getenv("ORACLE_DSN", "com-dbdv:1521/COMDB")
    ORACLE_USER = os.getenv("ORACLE_USER", "NAM_TASK")
    ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD", "task1nam")

    # Azure AD認証設定
    AZURE_AD_CLIENT_ID = os.getenv("AZURE_AD_CLIENT_ID")
    AZURE_AD_CLIENT_SECRET = os.getenv("AZURE_AD_CLIENT_SECRET")
    AZURE_AD_TENANT_ID = os.getenv("AZURE_AD_TENANT_ID")
    AZURE_AD_REDIRECT_URI = os.getenv(
        "AZURE_AD_REDIRECT_URI", "http://localhost:5000/auth/callback"
    )
    AZURE_AD_AUTHORITY = f"https://login.microsoftonline.com/{os.getenv('AZURE_AD_TENANT_ID')}"

    # セッション設定
    SESSION_TYPE = os.getenv("SESSION_TYPE", "filesystem")
    SESSION_FILE_DIR = os.getenv("SESSION_FILE_DIR", "./flask_session")
    SESSION_PERMANENT = False
    SESSION_USE_SIGNER = False

    # ページング設定
    ITEMS_PER_PAGE = 100

    @staticmethod
    def init_app(app):
        """アプリケーション初期化時の処理"""
        pass


class DevelopmentConfig(Config):
    """開発環境設定"""

    DEBUG = True


class ProductionConfig(Config):
    """本番環境設定"""

    DEBUG = False
    ORACLE_DSN = os.getenv("ORACLE_DSN", "com-db:1521/COMDB")


class StagingConfig(Config):
    """ステージング環境設定"""

    DEBUG = False


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "staging": StagingConfig,
    "default": DevelopmentConfig,
}
