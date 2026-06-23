from flask import Blueprint, render_template, redirect, url_for
from app.utils.decorators import login_required
from app.services.user_service import UserService
from app.services.access_control import AccessControl
from app.models.report import Report

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def index():
    """トップページ（メニュー画面）"""
    user_info = UserService.get_current_user()

    # レポート一覧取得
    all_reports = Report.get_all_reports(is_admin=user_info.get("is_admin"))

    # アクセス可能なレポートのみフィルタリング
    accessible_reports = AccessControl.filter_accessible_reports(user_info, all_reports)

    # カテゴリ別にグループ化
    grouped_reports = AccessControl.group_reports_by_category(accessible_reports)

    return render_template(
        "index.html", user_info=user_info, grouped_reports=grouped_reports
    )
