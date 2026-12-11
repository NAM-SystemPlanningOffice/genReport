import json
from flask import current_app
from app.models.database import Database


class AuditLog:
    """管理画面操作ログ（GENREPORT.ADMIN_AUDIT_LOG）"""

    TABLE = "GENREPORT.ADMIN_AUDIT_LOG"
    MAX_DETAIL_BYTES = 4000  # OPERATION_DETAIL は VARCHAR2(4000 BYTE)

    # ログ対象外の列（操作者・日時はログ自体の列で記録される）
    EXCLUDE_KEYS = {"created_by", "updated_by", "created_at", "updated_at"}

    @staticmethod
    def write(user_info, operation_type, table_name, record_id, detail=None):
        """
        操作ログを1件出力する。

        ログ出力の失敗は本来の管理操作を妨げないよう、例外は握りつぶして
        アプリケーションログにのみ記録する。

        Args:
            user_info (dict): 操作者（user_cd, user_name）
            operation_type (str): CREATE / UPDATE / DELETE
            table_name (str): 対象テーブル名
            record_id (str): 対象レコードID
            detail (dict): 操作詳細（JSONとして保存）
        """
        sql = f"""
            INSERT INTO {AuditLog.TABLE} (
                USER_ID, USER_NAME, OPERATION_TYPE,
                TABLE_NAME, RECORD_ID, OPERATION_DETAIL, OPERATION_TIMESTAMP
            ) VALUES (
                :user_id, :user_name, :operation_type,
                :table_name, :record_id, :operation_detail, SYSTIMESTAMP
            )
        """
        params = {
            "user_id": (user_info or {}).get("user_cd") or "UNKNOWN",
            "user_name": (user_info or {}).get("user_name"),
            "operation_type": operation_type,
            "table_name": table_name,
            "record_id": str(record_id) if record_id is not None else None,
            "operation_detail": AuditLog._to_detail_json(detail),
        }

        try:
            Database.execute_update(sql, params)
        except Exception as e:
            current_app.logger.error(f"監査ログ出力エラー: {e}")

    @staticmethod
    def build_diff(before, after):
        """
        変更前後の差分を作成する。

        Args:
            before (dict): 変更前の値（新規作成時は空）
            after (dict): 変更後の値

        Returns:
            dict: {項目名: {"before": 値, "after": 値}}（変更があった項目のみ）
        """
        diff = {}
        for key, new_value in after.items():
            if key in AuditLog.EXCLUDE_KEYS:
                continue
            old_value = before.get(key)
            if AuditLog._normalize(old_value) != AuditLog._normalize(new_value):
                diff[key] = {"before": old_value, "after": new_value}
        return diff

    @staticmethod
    def _normalize(value):
        """比較用に値を正規化（None/空文字、数値の型差を吸収）"""
        if value is None or value == "":
            return None
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
        return str(value)

    @staticmethod
    def _to_detail_json(detail):
        """4000バイトに収まるJSON文字列へ変換（超過時は項目名のみに縮退）"""
        if detail is None:
            return None

        text = json.dumps(detail, ensure_ascii=False, default=str)
        if len(text.encode("utf-8")) <= AuditLog.MAX_DETAIL_BYTES:
            return text

        # 値が長大（SQL等）な場合は、変更項目名のみ記録
        summary = {k: v for k, v in detail.items() if not isinstance(v, dict)}
        summary["changed_fields"] = [k for k, v in detail.items() if isinstance(v, dict)]
        summary["truncated"] = True
        text = json.dumps(summary, ensure_ascii=False, default=str)

        # それでも超える場合はバイト単位で切り詰め
        return text.encode("utf-8")[: AuditLog.MAX_DETAIL_BYTES].decode("utf-8", "ignore")
