from io import BytesIO
from datetime import datetime
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font, PatternFill, Alignment, Protection
from openpyxl.utils import get_column_letter


class ExcelService:
    """Excel出力サービス"""

    @staticmethod
    def export_to_excel(
        report_def,
        columns,
        data,
        form_columns=None,
        form_password=None,
        header_items=None,
    ):
        """
        レポートデータをExcelファイルとして出力

        Args:
            report_def (dict): レポート定義
            columns (list): カラム定義のリスト [{"name": "user_id", "label": "ユーザーID"}, ...]
            data (list): データのリスト [{"user_id": "U001", "user_name": "山田"}, ...]
            form_columns (list): 申請書モード時の変更検知対象列名（省略時は通常のExcel出力）
            form_password (str): 申請書モード時のシート保護パスワード（省略時はパスワードなし）
            header_items (list): 表の上に1項目1行で出力する [(項目名, 値), ...]（申請書のキー項目用）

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

        # 表の上に項目名・値を1項目1行で出力し、明細の見出しはその下から始める
        header_items = header_items or []
        for i, (label, value) in enumerate(header_items, start=1):
            label_cell = ws.cell(row=i, column=1, value=label)
            label_cell.font = header_font
            label_cell.fill = header_fill
            ws.cell(row=i, column=2, value=value).alignment = Alignment(
                horizontal="left"
            )
        # 明細の見出し行（キー項目がある場合は1行空ける）
        hr = len(header_items) + 2 if header_items else 1

        # ヘッダー行を書き込み
        for col_idx, col_def in enumerate(columns, start=1):
            cell = ws.cell(row=hr, column=col_idx)
            cell.value = col_def.get("label", col_def["name"])
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # データ行を書き込み
        for row_idx, record in enumerate(data, start=hr + 1):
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
            column_letter = get_column_letter(col_idx)
            max_length = len(str(col_def.get("label", col_def["name"])))
            if col_idx <= 2:
                # キー項目行（A列=項目名、B列=値）も幅計算に含める
                for item in header_items:
                    v = str(item[col_idx - 1])
                    max_length = max(max_length, sum(2 if ord(c) > 127 else 1 for c in v))

            # データから最大文字数を取得
            for record in data:
                value = str(record.get(col_def["name"], ""))
                # 日本語は2バイトとしてカウント
                length = sum(2 if ord(c) > 127 else 1 for c in value)
                max_length = max(max_length, length)

            # 列幅を設定（最大50）
            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

        # 申請書モード: 変更検知用の非表示列・条件付き書式・シート保護
        if form_columns:
            ExcelService._apply_form_mode(
                ws, columns, data, form_columns, form_password, hr
            )

        # BytesIOに保存
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        return output

    @staticmethod
    def _apply_form_mode(ws, columns, data, form_columns, password=None, hr=1):
        """
        申請書モードの加工を行う

        - 指定列の元の値を、データ列の右側の非表示列に保持
        - 元の列に条件付き書式を列全体（明細見出し行の次行以降）へ設定し、非表示列と異なれば赤字
          （新規追記行は非表示列が空のため、入力すると赤字になる）
        - シートを保護: 行削除・列の追加/削除・非表示列の再表示を禁止
          （行の挿入、セルの編集は可能）
        """
        names = [c["name"] for c in columns]
        targets = [n for n in form_columns if n in names]
        if not targets:
            return

        max_row = 1048576  # Excelの最大行（新しい行への追記も検知するため列全体に設定）
        red_font = Font(color="FFFF0000", bold=True)
        unlocked = Protection(locked=False)

        # 編集可能にするため、データ列は列単位・セル単位でロック解除
        for col_idx in range(1, len(columns) + 1):
            letter = get_column_letter(col_idx)
            ws.column_dimensions[letter].protection = unlocked
            for row_idx in range(hr + 1, len(data) + hr + 1):
                ws.cell(row=row_idx, column=col_idx).protection = unlocked

        for k, name in enumerate(targets):
            src_idx = names.index(name) + 1
            copy_idx = len(columns) + 1 + k
            src_letter = get_column_letter(src_idx)
            copy_letter = get_column_letter(copy_idx)

            # 元値のコピー（ヘッダー＋データ）
            ws.cell(row=hr, column=copy_idx).value = f"{name}_orig"
            for row_idx, record in enumerate(data, start=hr + 1):
                ws.cell(row=row_idx, column=copy_idx).value = record.get(name)

            # 非表示（シート保護により再表示不可）
            ws.column_dimensions[copy_letter].hidden = True

            # 条件付き書式: 値が元値と異なれば赤字（文字列化して大小文字も区別）
            formula = f'NOT(EXACT({src_letter}{hr + 1}&"",{copy_letter}{hr + 1}&""))'
            ws.conditional_formatting.add(
                f"{src_letter}{hr + 1}:{src_letter}{max_row}",
                FormulaRule(formula=[formula], font=red_font),
            )

        # シート保護（パスワードなし）。Trueが「禁止」を意味する
        prot = ws.protection
        prot.sheet = True
        if password:
            prot.set_password(password)
        prot.deleteRows = True
        prot.insertColumns = True
        prot.deleteColumns = True
        prot.formatColumns = True  # 非表示列の再表示を防ぐ
        prot.insertRows = False  # 追記のため行挿入は許可
        prot.formatRows = False
        prot.formatCells = False  # 書式変更は許可（赤字のCFは影響を受けない）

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
