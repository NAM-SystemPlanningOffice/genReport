import json
import os
from dotenv import load_dotenv

load_dotenv()


def _load_oracle_comdb():
    """ORACLE_COMDB（JSON文字列）をdictとして読み込む"""
    raw = os.getenv("ORACLE_COMDB")
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"ORACLE_COMDB がJSONとして不正です: {e}") from e
    missing = [k for k in ("dsn", "user", "password") if not data.get(k)]
    if missing:
        raise RuntimeError(f"ORACLE_COMDB に必須キーがありません: {', '.join(missing)}")
    return data


_ORACLE_COMDB = _load_oracle_comdb()


class Config:
    """アプリケーション設定"""

    # Flask設定
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")

    # Oracle DB接続設定（thin mode固定）
    # 環境変数 ORACLE_COMDB（Key Vault参照）にJSON形式で設定する
    #   {"dsn":"host:1521/COMDB","user":"...","password":"..."}
    ORACLE_DSN = _ORACLE_COMDB.get("dsn")
    ORACLE_USER = _ORACLE_COMDB.get("user")
    ORACLE_PASSWORD = _ORACLE_COMDB.get("password")

    # 申請書Excelのシート保護パスワード（未設定の場合はパスワードなしで保護）
    EXCEL_FORM_PASSWORD = os.getenv("EXCEL_FORM_PASSWORD")

    # 認証はApp Service認証(Entra ID)を使用。アプリ側の認証設定は不要。
    # ローカル検証用: 認証ヘッダーが無い場合に使うユーザーID（productionでは無効）
    DEV_USER_ID = os.getenv("DEV_USER_ID")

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

    @staticmethod
    def init_app(app):
        # セッション署名に使うため、本番ではSECRET_KEY必須
        if not os.getenv("SECRET_KEY"):
            raise RuntimeError("SECRET_KEY が設定されていません")


class StagingConfig(Config):
    """ステージング環境設定"""

    DEBUG = False


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "staging": StagingConfig,
    "default": DevelopmentConfig,
}
