class AccessControl:
    """アクセス制御サービス"""

    @staticmethod
    def can_access_report(user_info, report_def):
        """
        レポートへのアクセス権をチェック

        Args:
            user_info (dict): ユーザー情報
            report_def (dict): レポート定義

        Returns:
            bool: アクセス可能な場合True
        """
        # 開発中フラグのチェック
        if report_def.get("is_development") == "Y" and not user_info.get("is_admin"):
            return False

        # アクセス制御タイプによる判定
        access_control = report_def.get("access_control", "ALL")

        if access_control == "ALL":
            # 全員アクセス可
            return True

        elif access_control == "SHOZOKU":
            # 所属によるアクセス制御
            allowed_shozoku = report_def.get("allowed_shozoku", [])
            user_shozoku = user_info.get("shozoku")
            return user_shozoku in allowed_shozoku

        elif access_control == "USER":
            # ユーザーによるアクセス制御
            allowed_users = report_def.get("allowed_users", [])
            user_cd = user_info.get("user_cd")
            return user_cd in allowed_users

        return False

    @staticmethod
    def filter_accessible_reports(user_info, reports):
        """
        アクセス可能なレポートのみをフィルタリング

        Args:
            user_info (dict): ユーザー情報
            reports (list): レポート定義のリスト

        Returns:
            list: アクセス可能なレポートのリスト
        """
        return [
            report
            for report in reports
            if AccessControl.can_access_report(user_info, report)
        ]

    @staticmethod
    def group_reports_by_category(reports):
        """
        レポートをカテゴリ別にグループ化

        Args:
            reports (list): レポート定義のリスト

        Returns:
            dict: カテゴリ別レポート
                {
                    "ユーザー管理": [report1, report2, ...],
                    "タスク管理": [report3, ...],
                    ...
                }
        """
        grouped = {}

        for report in reports:
            category = report.get("category") or "その他"
            if category not in grouped:
                grouped[category] = []
            grouped[category].append(report)

        return grouped
