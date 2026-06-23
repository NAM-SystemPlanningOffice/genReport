from io import BytesIO
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


class ExcelService:
    """Excel出力サービス"""

    @staticmethod
    def export_to_excel(report_def, columns, data):
        """
        レポートデータをExcelファイルとして出力

        Args:
            report_def (dict): レポート定義
            columns (list): カラム定義のリスト [{"name": "user_id", "label": "ユーザーID"}, ...]
            data (list): データのリスト [{"user_id": "U001", "user_name": "山田"}, ...]

        Returns:
            BytesIO: Excelファイルのバイナリデータ
        """
        # Workbook作成
        wb = Workbook()
        ws = wb.active
        ws.title = ExcelService.get_sheet_name(report_def)

        # ヘッダースタイル
        header_font = Font(bold=True)
        header_fill = PatternFill(
            start_color="DDDDDD", end_color="DDDDDD", fill_type="solid"
        )
        header_alignment = Alignment(horizontal="center", vertical="center")

        # ヘッダー行を書き込み
        for col_idx, col_def in enumerate(columns, start=1):
            cell = ws.cell(row=1, column=col_idx)
            cell.value = col_def.get("label", col_def["name"])
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # データ行を書き込み
        for row_idx, record in enumerate(data, start=2):
            for col_idx, col_def in enumerate(columns, start=1):
                cell = ws.cell(row=row_idx, column=col_idx)
                col_name = col_def["name"]
                cell.value = record.get(col_name)

                # セルの配置設定（上詰め、折り返し）
                if isinstance(cell.value, (int, float)):
                    # 数値は右寄せ、上詰め
                    cell.alignment = Alignment(horizontal="right", vertical="top", wrap_text=True)
                else:
                    # 文字列は左寄せ、上詰め、折り返し
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

        # 列幅の自動調整
        for col_idx, col_def in enumerate(columns, start=1):
            column_letter = ws.cell(row=1, column=col_idx).column_letter
            max_length = len(str(col_def.get("label", col_def["name"])))

            # データから最大文字数を取得
            for record in data:
                value = str(record.get(col_def["name"], ""))
                # 日本語は2バイトとしてカウント
                length = sum(2 if ord(c) > 127 else 1 for c in value)
                max_length = max(max_length, length)

            # 列幅を設定（最大50）
            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

        # BytesIOに保存
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        return output

    @staticmethod
    def generate_filename(report_def, key_params=None):
        """
        ダウンロードファイル名を生成

        Args:
            report_def (dict): レポート定義
            key_params (dict): キーパラメータ（詳細画面用、オプション）

        Returns:
            str: ファイル名
        """
        excel_filename = report_def.get("excel_filename")
        report_name = report_def.get("report_name", "report")

        if excel_filename:
            filename = excel_filename
            # プレースホルダーを置換
            filename = filename.replace("{date}", datetime.now().strftime("%Y%m%d"))
            filename = filename.replace(
                "{datetime}", datetime.now().strftime("%Y%m%d_%H%M%S")
            )
            filename = filename.replace("{report_name}", report_name)

            # キーパラメータのプレースホルダーを置換
            if key_params:
                for key, value in key_params.items():
                    filename = filename.replace(f"{{{key}}}", str(value))
        else:
            # デフォルトファイル名
            if key_params:
                # キー項目の値を_で連結
                key_str = "_".join(str(v) for v in key_params.values())
                filename = f"{report_name}_{key_str}_{datetime.now().strftime('%Y%m%d')}.xlsx"
            else:
                filename = f"{report_name}_{datetime.now().strftime('%Y%m%d')}.xlsx"

        return filename

    @staticmethod
    def get_sheet_name(report_def):
        """
        シート名を取得

        Args:
            report_def (dict): レポート定義

        Returns:
            str: シート名
        """
        return report_def.get("excel_sheet_name") or "Sheet1"
