from functools import wraps
from flask import redirect, url_for, flash, abort
from app.services.user_service import UserService
from app.services.access_control import AccessControl
from app.models.report import Report


def login_required(f):
    """ログイン必須デコレータ"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not UserService.is_logged_in():
            flash("ログインが必要です", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)

    return decorated_function


def admin_required(f):
    """管理者権限必須デコレータ"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not UserService.is_logged_in():
            flash("ログインが必要です", "warning")
            return redirect(url_for("auth.login"))

        user_info = UserService.get_current_user()
        if not user_info.get("is_admin"):
            flash("管理者権限が必要です", "danger")
            abort(403)

        return f(*args, **kwargs)

    return decorated_function


def report_access_required(f):
    """レポートアクセス権チェックデコレータ"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not UserService.is_logged_in():
            flash("ログインが必要です", "warning")
            return redirect(url_for("auth.login"))

        # report_id をルートパラメータから取得
        report_id = kwargs.get("report_id")
        if not report_id:
            abort(400, "レポートIDが指定されていません")

        # レポート定義取得
        report_def = Report.get_report_by_id(report_id)
        if not report_def:
            abort(404, "レポートが見つかりません")

        # アクセス権チェック
        user_info = UserService.get_current_user()
        if not AccessControl.can_access_report(user_info, report_def):
            flash("このレポートへのアクセス権がありません", "danger")
            abort(403)

        return f(*args, **kwargs)

    return decorated_function
