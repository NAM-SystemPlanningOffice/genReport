from flask import Blueprint, abort, render_template, redirect, url_for, request, flash, session
from app.services.user_service import UserService, PRINCIPAL_NAME_HEADER

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login")
def login():
    """ログイン処理（Entra ID認証済みのIDからユーザー情報を設定）"""
    user_cd = UserService.get_authenticated_user_cd()

    if not user_cd:
        abort(401, "認証情報を取得できません")

    # ユーザー情報取得
    shozoku_list = UserService.get_shozoku_list(user_cd)

    if not shozoku_list:
        # 所属情報が無くても、ADMIN_USERS登録の管理者はログイン可
        if UserService.set_admin_only_user(user_cd):
            return redirect(url_for("main.index"))
        abort(403, f"ユーザーが登録されていません: {user_cd}")

    # 所属が1つの場合は自動選択
    if len(shozoku_list) == 1:
        UserService.set_current_user(user_cd, shozoku_list[0]["shozoku"])
        return redirect(url_for("main.index"))

    # 所属が複数の場合は選択画面へ
    session["temp_user_cd"] = user_cd
    session["temp_shozoku_list"] = shozoku_list
    return redirect(url_for("auth.select_shozoku"))


@auth_bp.route("/select_shozoku", methods=["GET", "POST"])
def select_shozoku():
    """所属選択画面"""
    if "temp_user_cd" not in session or "temp_shozoku_list" not in session:
        flash("セッションが切れました。再度ログインしてください", "warning")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        shozoku = request.form.get("shozoku")
        user_cd = session.get("temp_user_cd")

        if not shozoku:
            flash("所属を選択してください", "danger")
            return render_template(
                "auth/select_shozoku.html",
                shozoku_list=session["temp_shozoku_list"],
            )

        # ユーザー情報をセッションに保存
        user_info = UserService.set_current_user(user_cd, shozoku)

        if not user_info:
            flash("所属の設定に失敗しました", "danger")
            return redirect(url_for("auth.login"))

        # 一時セッションをクリア
        session.pop("temp_user_cd", None)
        session.pop("temp_shozoku_list", None)

        flash(
            f"ログインしました: {user_info['user_name']} ({user_info['shozoku_name']})",
            "success",
        )
        return redirect(url_for("main.index"))

    return render_template(
        "auth/select_shozoku.html", shozoku_list=session["temp_shozoku_list"]
    )


@auth_bp.route("/switch_shozoku", methods=["GET", "POST"])
def switch_shozoku():
    """所属切り替え"""
    if not UserService.is_logged_in():
        return redirect(url_for("auth.login"))

    user_cd = session.get("user_cd")
    user_info = UserService.get_current_user()
    shozoku_list = UserService.get_shozoku_list(user_cd)

    if request.method == "POST":
        shozoku = request.form.get("shozoku")

        if not shozoku:
            flash("所属を選択してください", "danger")
            return render_template("auth/switch_shozoku.html", shozoku_list=shozoku_list, user_info=user_info)

        if UserService.switch_shozoku(shozoku):
            user_info = UserService.get_current_user()
            flash(f"所属を切り替えました: {user_info['shozoku_name']}", "success")
            return redirect(url_for("main.index"))
        else:
            flash("所属の切り替えに失敗しました", "danger")

    return render_template("auth/switch_shozoku.html", shozoku_list=shozoku_list, user_info=user_info)


@auth_bp.route("/logout")
def logout():
    """ログアウト"""
    UserService.logout()
    # App Service認証済みの場合はEasy Authのサインアウトへ
    if request.headers.get(PRINCIPAL_NAME_HEADER):
        return redirect("/.auth/logout")
    flash("ログアウトしました", "info")
    return redirect(url_for("auth.login"))
