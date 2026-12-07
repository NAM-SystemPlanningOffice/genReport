from flask import (
    Blueprint,
    render_template,
    request,
    flash,
    redirect,
    url_for,
    send_file,
    jsonify,
    current_app,
)
from app.utils.decorators import login_required, report_access_required
from app.services.user_service import UserService
from app.services.report_service import ReportService
from app.services.excel_service import ExcelService
from app.models.report import Report
from app.models.search_field import SearchField

report_bp = Blueprint("report", __name__, url_prefix="/report")


@report_bp.route("/<report_id>")
@login_required
@report_access_required
def search(report_id):
    """検索画面表示"""
    user_info = UserService.get_current_user()
    report_def = Report.get_report_by_id(report_id)

    # 検索フィールド定義を取得（動的プルダウン含む）
    user_context = {
        "user_cd": user_info.get("user_cd"),
        "shozoku": user_info.get("shozoku"),
        "shozoku_name": user_info.get("shozoku_name"),
        "department_main": user_info.get("department_main"),
    }
    search_fields = Report.get_search_fields(report_id, user_context)

    return render_template(
        "report/search.html",
        user_info=user_info,
        report_def=report_def,
        search_fields=search_fields,
    )


@report_bp.route("/<report_id>/execute", methods=["GET", "POST"])
@login_required
@report_access_required
def execute_search(report_id):
    """検索実行"""
    # GETリクエストの場合は検索画面にリダイレクト
    if request.method == "GET":
        return redirect(url_for("report.search", report_id=report_id))

    user_info = UserService.get_current_user()
    report_def = Report.get_report_by_id(report_id)

    # 検索パラメータ取得
    search_params = request.form.to_dict()

    # バリデーション
    errors = ReportService.validate_search_params(report_def, search_params)
    if errors:
        for error in errors:
            flash(error, "danger")

        # エラー時も検索フィールド定義を渡す
        user_context = {
            "user_cd": user_info.get("user_cd"),
            "shozoku": user_info.get("shozoku"),
            "shozoku_name": user_info.get("shozoku_name"),
            "department_main": user_info.get("department_main"),
        }
        search_fields = Report.get_search_fields(report_id, user_context)

        return render_template(
            "report/search.html",
            user_info=user_info,
            report_def=report_def,
            search_fields=search_fields,
            search_params=search_params,
        )

    try:
        # 検索実行
        columns, rows = ReportService.execute_search(
            report_id, search_params, user_info
        )

        # 詳細リンク用のURLを各行に追加
        if report_def.get("has_detail") == "Y":
            for row in rows:
                detail_params = {"report_id": report_id}
                for key_col in report_def.get("detail_key_columns", []):
                    if key_col in row:
                        detail_params[key_col] = row[key_col]
                row["_detail_url"] = url_for("report.detail", **detail_params)

        return render_template(
            "report/result.html",
            user_info=user_info,
            report_def=report_def,
            search_params=search_params,
            columns=columns,
            rows=rows,
        )

    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"検索エラー詳細:\n{error_detail}")

        # SQLも出力
        print(f"実行しようとしたSQL: {report_def.get('search_sql', 'N/A')}")

        flash(f"検索エラー: {str(e)}", "danger")

        # エラー時も検索フィールド定義を渡す
        user_context = {
            "user_cd": user_info.get("user_cd"),
            "shozoku": user_info.get("shozoku"),
            "shozoku_name": user_info.get("shozoku_name"),
            "department_main": user_info.get("department_main"),
        }
        search_fields = Report.get_search_fields(report_id, user_context)

        return render_template(
            "report/search.html",
            user_info=user_info,
            report_def=report_def,
            search_fields=search_fields,
            search_params=search_params,
        )


@report_bp.route("/<report_id>/detail")
@login_required
@report_access_required
def detail(report_id):
    """詳細画面表示"""
    user_info = UserService.get_current_user()
    report_def = Report.get_report_by_id(report_id)

    # 詳細画面がない場合
    if report_def["has_detail"] != "Y":
        flash("このレポートに詳細画面はありません", "warning")
        return redirect(url_for("report.search", report_id=report_id))

    # キーパラメータ取得
    key_params = {}
    for key_col in report_def["detail_key_columns"]:
        key_params[key_col] = request.args.get(key_col)

    # キーパラメータが不足している場合
    if not all(key_params.values()):
        missing_keys = [k for k, v in key_params.items() if not v]
        flash(f"キーパラメータが不足しています: {', '.join(missing_keys)}", "danger")
        return redirect(url_for("report.search", report_id=report_id))

    try:
        # 詳細データ取得
        columns, rows = ReportService.execute_detail(report_id, key_params, user_info)

        return render_template(
            "report/detail.html",
            user_info=user_info,
            report_def=report_def,
            key_params=key_params,
            columns=columns,
            rows=rows,
        )

    except Exception as e:
        flash(f"詳細取得エラー: {str(e)}", "danger")
        return redirect(url_for("report.search", report_id=report_id))


@report_bp.route("/<report_id>/export")
@login_required
@report_access_required
def export(report_id):
    """Excel出力（検索結果）"""
    user_info = UserService.get_current_user()
    report_def = Report.get_report_by_id(report_id)

    # Excel出力が無効な場合
    if report_def["excel_enabled"] != "Y":
        flash("このレポートはExcel出力できません", "warning")
        return redirect(url_for("report.search", report_id=report_id))

    # 検索パラメータ取得（クエリパラメータから）
    search_params = request.args.to_dict()

    try:
        # 検索実行
        columns, rows = ReportService.execute_search(
            report_id, search_params, user_info
        )

        # Excel生成
        excel_file = ExcelService.export_to_excel(report_def, columns, rows)
        filename = ExcelService.generate_filename(report_def)

        return send_file(
            excel_file,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=filename,
        )

    except Exception as e:
        flash(f"Excel出力エラー: {str(e)}", "danger")
        return redirect(url_for("report.search", report_id=report_id))


@report_bp.route("/<report_id>/export_detail")
@login_required
@report_access_required
def export_detail(report_id):
    """Excel出力（詳細画面）"""
    user_info = UserService.get_current_user()
    report_def = Report.get_report_by_id(report_id)

    # Excel出力が無効な場合
    if report_def["excel_enabled"] != "Y":
        flash("このレポートはExcel出力できません", "warning")
        return redirect(url_for("report.search", report_id=report_id))

    # 詳細画面がない場合
    if report_def["has_detail"] != "Y":
        flash("このレポートに詳細画面はありません", "warning")
        return redirect(url_for("report.search", report_id=report_id))

    # キーパラメータ取得
    key_params = {}
    for key_col in report_def["detail_key_columns"]:
        key_params[key_col] = request.args.get(key_col)

    try:
        # 詳細データ取得
        columns, rows = ReportService.execute_detail(report_id, key_params, user_info)

        # Excel生成
        excel_file = ExcelService.export_to_excel(report_def, columns, rows)
        filename = ExcelService.generate_filename(report_def, key_params)

        return send_file(
            excel_file,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=filename,
        )

    except Exception as e:
        flash(f"Excel出力エラー: {str(e)}", "danger")
        return redirect(url_for("report.detail", report_id=report_id, **key_params))


def _send_form_excel(report_def, columns, rows, key_params=None):
    """申請書（変更検知付きExcel）を返す（詳細画面専用）"""
    # キー項目を1項目1行で表の上に出力（項目名は列定義のラベル、なければ列名）
    # 項目名は 詳細列定義 → 検索結果列定義(RESULT_COLUMNS) → 列名 の順で解決
    labels = {
        c["name"]: c.get("label", c["name"])
        for c in (report_def.get("result_columns") or [])
    }
    labels.update({c["name"]: c.get("label", c["name"]) for c in columns})
    header_items = [(labels.get(k, k), v) for k, v in (key_params or {}).items()]

    excel_file = ExcelService.export_to_excel(
        report_def,
        columns,
        rows,
        form_columns=report_def["excel_form_columns"],
        form_password=current_app.config.get("EXCEL_FORM_PASSWORD"),
        header_items=header_items,
    )
    filename = ExcelService.generate_filename(report_def, key_params)
    return send_file(
        excel_file,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=filename,
    )


@report_bp.route("/<report_id>/export_detail_form")
@login_required
@report_access_required
def export_detail_form(report_id):
    """申請書出力（詳細画面）"""
    user_info = UserService.get_current_user()
    report_def = Report.get_report_by_id(report_id)

    if (
        report_def["excel_enabled"] != "Y"
        or report_def["has_detail"] != "Y"
        or not report_def["excel_form_columns"]
    ):
        flash("このレポートは申請書出力できません", "warning")
        return redirect(url_for("report.search", report_id=report_id))

    key_params = {}
    for key_col in report_def["detail_key_columns"]:
        key_params[key_col] = request.args.get(key_col)

    try:
        columns, rows = ReportService.execute_detail(report_id, key_params, user_info)
        return _send_form_excel(report_def, columns, rows, key_params)

    except Exception as e:
        flash(f"申請書出力エラー: {str(e)}", "danger")
        return redirect(url_for("report.detail", report_id=report_id, **key_params))


@report_bp.route("/api/field/<field_id>/options")
@login_required
def get_field_options(field_id):
    """動的プルダウンの選択肢を取得（AJAX用）"""
    try:
        user_info = UserService.get_current_user()
        user_context = {
            "user_cd": user_info.get("user_cd"),
            "shozoku": user_info.get("shozoku"),
            "shozoku_name": user_info.get("shozoku_name"),
            "department_main": user_info.get("department_main"),
        }

        options = SearchField.get_dynamic_options(field_id, user_context)
        return jsonify({"success": True, "options": options})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
