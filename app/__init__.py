from flask import Flask
from flask_session import Session
from app.config import config
from app.models.database import Database


def create_app(config_name="default"):
    """Flaskアプリケーションファクトリー"""
    app = Flask(__name__)

    # 設定読み込み
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)

    # セッション初期化
    Session(app)

    # DB接続クローズ（リクエスト終了時）
    app.teardown_appcontext(Database.close_connection)

    # Blueprintを登録
    from app.routes import auth_bp, main_bp, report_bp, admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(admin_bp)

    # エラーハンドラー登録
    register_error_handlers(app)

    return app


def register_error_handlers(app):
    """エラーハンドラー登録"""

    @app.errorhandler(403)
    def forbidden(e):
        return "アクセス権限がありません", 403

    @app.errorhandler(404)
    def not_found(e):
        return "ページが見つかりません", 404

    @app.errorhandler(500)
    def internal_server_error(e):
        app.logger.error(f"Internal Server Error: {e}")
        return "サーバーエラーが発生しました", 500
