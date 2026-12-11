import json
from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from app.utils.decorators import login_required, admin_required
from app.services.user_service import UserService
from app.services.report_service import ReportService
from app.models.report import Report
from app.models.search_field import SearchField
from app.models.audit_log import AuditLog

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@login_required
@admin_required
def index():
    """管理画面トップ"""
    return redirect(url_for("admin.reports"))


@admin_bp.route("/reports")
@login_required
@admin_required
def reports():
    """レポート定義一覧"""
    user_info = UserService.get_current_user()

    # 全レポート取得（開発中も含む）
    all_reports = Report.get_all_reports(is_admin=True)

    return render_template(
        "admin/report_list.html", user_info=user_info, reports=all_reports
    )


@admin_bp.route("/reports/new", methods=["GET"])
@login_required
@admin_required
def new_report():
    """レポート定義新規作成画面"""
    user_info = UserService.get_current_user()

    return render_template("admin/report_form.html", user_info=user_info, report=None)


@admin_bp.route("/reports/create", methods=["POST"])
@login_required
@admin_required
def create_report():
    """レポート定義作成処理"""
    user_info = UserService.get_current_user()

    try:
        # フォームデータ取得
        report_data = _get_report_data_from_form()
        report_data["created_by"] = user_info["user_cd"]
        report_data["updated_by"] = user_info["user_cd"]

        # 作成
        Report.create_report(report_data)
        AuditLog.write(
            user_info, "CREATE", "REPORT_DEFINITION", report_data["report_id"],
            AuditLog.build_diff({}, Report._prepare_params(report_data)),
        )

        flash("レポート定義を作成しました", "success")
        return redirect(url_for("admin.reports"))

    except Exception as e:
        flash(f"作成エラー: {str(e)}", "danger")
        return render_template(
            "admin/report_form.html", user_info=user_info, report=None
        )


@admin_bp.route("/reports/<report_id>/edit", methods=["GET"])
@login_required
@admin_required
def edit_report(report_id):
    """レポート定義編集画面"""
    user_info = UserService.get_current_user()
    report = Report.get_report_by_id(report_id)

    if not report:
        flash("レポートが見つかりません", "danger")
        return redirect(url_for("admin.reports"))

    # JSON項目を日本語が読めるようにエンコード
    if report.get('search_items'):
        report['search_items_json'] = json.dumps(report['search_items'], ensure_ascii=False, indent=2)
    else:
        report['search_items_json'] = '[]'

    if report.get('result_columns'):
        report['result_columns_json'] = json.dumps(report['result_columns'], ensure_ascii=False, indent=2)
    else:
        report['result_columns_json'] = ''

    if report.get('detail_columns'):
        report['detail_columns_json'] = json.dumps(report['detail_columns'], ensure_ascii=False, indent=2)
    else:
        report['detail_columns_json'] = ''

    if report.get('allowed_shozoku'):
        report['allowed_shozoku_json'] = json.dumps(report['allowed_shozoku'], ensure_ascii=False)
    else:
        report['allowed_shozoku_json'] = '[]'

    if report.get('allowed_users'):
        report['allowed_users_json'] = json.dumps(report['allowed_users'], ensure_ascii=False)
    else:
        report['allowed_users_json'] = '[]'

    return render_template("admin/report_form.html", user_info=user_info, report=report)


@admin_bp.route("/reports/<report_id>/update", methods=["POST"])
@login_required
@admin_required
def update_report(report_id):
    """レポート定義更新処理"""
    user_info = UserService.get_current_user()

    try:
        # フォームデータ取得
        report_data = _get_report_data_from_form()
        report_data["updated_by"] = user_info["user_cd"]

        # 更新
        before = Report.get_report_by_id(report_id)
        Report.update_report(report_id, report_data)
        _audit_update(
            user_info, "REPORT_DEFINITION", report_id, before,
            Report._prepare_params(report_data), Report._prepare_params,
        )

        flash("レポート定義を更新しました", "success")
        return redirect(url_for("admin.reports"))

    except Exception as e:
        flash(f"更新エラー: {str(e)}", "danger")
        report = Report.get_report_by_id(report_id)
        return render_template(
            "admin/report_form.html", user_info=user_info, report=report
        )


@admin_bp.route("/reports/<report_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_report(report_id):
    """レポート定義削除（論理削除）"""
    user_info = UserService.get_current_user()
    try:
        before = Report.get_report_by_id(report_id)
        Report.delete_report(report_id)
        AuditLog.write(
            user_info, "DELETE", "REPORT_DEFINITION", report_id,
            {"logical_delete": True, "name": (before or {}).get("report_name")},
        )
        flash("レポート定義を削除しました", "success")
    except Exception as e:
        flash(f"削除エラー: {str(e)}", "danger")

    return redirect(url_for("admin.reports"))


# ============================================================================
# 検索フィールド管理
# ============================================================================


@admin_bp.route("/fields")
@login_required
@admin_required
def fields():
    """検索フィールド定義一覧"""
    user_info = UserService.get_current_user()

    # 全フィールド取得
    all_fields = SearchField.get_all_fields(active_only=False)

    return render_template(
        "admin/field_list.html", user_info=user_info, fields=all_fields
    )


@admin_bp.route("/fields/new", methods=["GET"])
@login_required
@admin_required
def new_field():
    """検索フィールド定義新規作成画面"""
    user_info = UserService.get_current_user()

    return render_template("admin/field_form.html", user_info=user_info, field=None)


@admin_bp.route("/fields/create", methods=["POST"])
@login_required
@admin_required
def create_field():
    """検索フィールド定義作成処理"""
    user_info = UserService.get_current_user()

    try:
        # フォームデータ取得
        field_data = _get_field_data_from_form()
        field_data["created_by"] = user_info["user_cd"]
        field_data["updated_by"] = user_info["user_cd"]

        # 作成
        SearchField.create_field(field_data)
        AuditLog.write(
            user_info, "CREATE", "SEARCH_FIELD_DEFINITION", field_data["field_id"],
            AuditLog.build_diff({}, SearchField._prepare_params(field_data)),
        )

        flash("検索フィールド定義を作成しました", "success")
        return redirect(url_for("admin.fields"))

    except Exception as e:
        flash(f"作成エラー: {str(e)}", "danger")
        return render_template("admin/field_form.html", user_info=user_info, field=None)


@admin_bp.route("/fields/<field_id>/edit", methods=["GET"])
@login_required
@admin_required
def edit_field(field_id):
    """検索フィールド定義編集画面"""
    user_info = UserService.get_current_user()
    field = SearchField.get_field_by_id(field_id)

    if not field:
        flash("フィールドが見つかりません", "danger")
        return redirect(url_for("admin.fields"))

    # JSON項目を整形
    if field.get("static_options"):
        field["static_options_json"] = json.dumps(
            field["static_options"], ensure_ascii=False, indent=2
        )
    else:
        field["static_options_json"] = "[]"

    return render_template("admin/field_form.html", user_info=user_info, field=field)


@admin_bp.route("/fields/<field_id>/update", methods=["POST"])
@login_required
@admin_required
def update_field(field_id):
    """検索フィールド定義更新処理"""
    user_info = UserService.get_current_user()

    try:
        # フォームデータ取得
        field_data = _get_field_data_from_form()
        field_data["updated_by"] = user_info["user_cd"]

        # 更新
        before = SearchField.get_field_by_id(field_id)
        SearchField.update_field(field_id, field_data)
        _audit_update(
            user_info, "SEARCH_FIELD_DEFINITION", field_id, before,
            SearchField._prepare_params(field_data), SearchField._prepare_params,
        )

        flash("検索フィールド定義を更新しました", "success")
        return redirect(url_for("admin.fields"))

    except Exception as e:
        flash(f"更新エラー: {str(e)}", "danger")
        field = SearchField.get_field_by_id(field_id)
        return render_template("admin/field_form.html", user_info=user_info, field=field)


@admin_bp.route("/fields/<field_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_field(field_id):
    """検索フィールド定義削除（論理削除）"""
    user_info = UserService.get_current_user()
    try:
        before = SearchField.get_field_by_id(field_id)
        SearchField.delete_field(field_id)
        AuditLog.write(
            user_info, "DELETE", "SEARCH_FIELD_DEFINITION", field_id,
            {"logical_delete": True, "name": (before or {}).get("field_label")},
        )
        flash("検索フィールド定義を削除しました", "success")
    except Exception as e:
        flash(f"削除エラー: {str(e)}", "danger")

    return redirect(url_for("admin.fields"))


def _audit_update(user_info, table_name, record_id, before, after_params, prepare):
    """更新の監査ログを出力（変更があった項目のみ前後値を記録）"""
    before_params = prepare(before) if before else {}
    diff = AuditLog.build_diff(before_params, after_params)
    AuditLog.write(user_info, "UPDATE", table_name, record_id, diff)


def _get_field_data_from_form():
    """フォームデータをフィールド定義用の辞書に変換"""

    def get_or_none(key, default=None):
        value = request.form.get(key, default)
        return None if value == "" else value

    def get_int_or_none(key):
        value = request.form.get(key)
        if value and value.strip():
            try:
                return int(value)
            except ValueError:
                return None
        return None

    def get_float_or_none(key):
        value = request.form.get(key)
        if value and value.strip():
            try:
                return float(value)
            except ValueError:
                return None
        return None

    field_data = {
        "field_id": request.form.get("field_id"),
        "field_label": request.form.get("field_label"),
        "field_type": request.form.get("field_type"),
        "field_order": get_int_or_none("field_order") or 0,
        "placeholder": get_or_none("placeholder"),
        "required": request.form.get("required", "0"),
        "default_value": get_or_none("default_value"),
        "dynamic_sql": get_or_none("dynamic_sql"),
        "validation_rule": get_or_none("validation_rule"),
        "min_length": get_int_or_none("min_length"),
        "max_length": get_int_or_none("max_length"),
        "min_value": get_float_or_none("min_value"),
        "max_value": get_float_or_none("max_value"),
        "help_text": get_or_none("help_text"),
        "is_active": request.form.get("is_active", "1"),
    }

    # static_options（JSON）
    try:
        static_options_json = request.form.get("static_options", "[]")
        if static_options_json.strip():
            field_data["static_options"] = json.loads(static_options_json)
        else:
            field_data["static_options"] = []
    except json.JSONDecodeError:
        field_data["static_options"] = []

    return field_data


@admin_bp.route("/reports/test_sql", methods=["POST"])
@login_required
@admin_required
def test_sql():
    """SQL動作確認（AJAX）"""
    sql = request.json.get("sql")
    params = request.json.get("params", {})

    if not sql:
        return jsonify({"success": False, "error": "SQLが指定されていません"})

    success, result = ReportService.test_sql(sql, params)

    if success:
        columns, rows = result
        # 最大10件まで返す
        limited_rows = rows[:10] if len(rows) > 10 else rows

        return jsonify(
            {
                "success": True,
                "columns": columns,
                "rows": limited_rows,
                "total_count": len(rows),
            }
        )
    else:
        return jsonify({"success": False, "error": result})


def _get_report_data_from_form():
    """フォームデータをレポート定義用の辞書に変換"""
    import json

    # 空文字列をNoneに変換するヘルパー
    def get_or_none(key, default=None):
        value = request.form.get(key, default)
        return None if value == "" else value

    report_data = {
        "report_id": request.form.get("report_id"),
        "report_name": request.form.get("report_name"),
        "report_description": get_or_none("report_description"),
        "category": request.form.get("category"),
        "search_description": get_or_none("search_description"),
        "search_sql": request.form.get("search_sql"),
        "has_detail": request.form.get("has_detail", "0"),
        "detail_key_columns": get_or_none("detail_key_columns"),
        "detail_sql": get_or_none("detail_sql"),
        "excel_enabled": request.form.get("excel_enabled", "1"),
        "excel_filename": get_or_none("excel_filename"),
        "excel_sheet_name": get_or_none("excel_sheet_name"),
        "excel_form_columns": get_or_none("excel_form_columns"),
        "access_control": request.form.get("access_control", "ALL"),
        "display_order": int(request.form.get("display_order", 999)),
        "is_active": request.form.get("is_active", "1"),
        "is_development": request.form.get("is_development", "0"),
    }

    # SEARCH_ITEMS: カンマ区切りのフィールドIDリスト
    search_items_str = request.form.get("search_items", "")
    report_data["search_items"] = search_items_str.strip()

    try:
        result_columns_json = request.form.get("result_columns", "")
        if result_columns_json:
            report_data["result_columns"] = json.loads(result_columns_json)
        else:
            report_data["result_columns"] = None
    except json.JSONDecodeError:
        report_data["result_columns"] = None

    try:
        detail_columns_json = request.form.get("detail_columns", "")
        if detail_columns_json:
            report_data["detail_columns"] = json.loads(detail_columns_json)
        else:
            report_data["detail_columns"] = None
    except json.JSONDecodeError:
        report_data["detail_columns"] = None

    try:
        allowed_shozoku_json = request.form.get("allowed_shozoku", "[]")
        report_data["allowed_shozoku"] = json.loads(allowed_shozoku_json)
    except json.JSONDecodeError:
        report_data["allowed_shozoku"] = []

    try:
        allowed_users_json = request.form.get("allowed_users", "[]")
        report_data["allowed_users"] = json.loads(allowed_users_json)
    except json.JSONDecodeError:
        report_data["allowed_users"] = []

    return report_data
