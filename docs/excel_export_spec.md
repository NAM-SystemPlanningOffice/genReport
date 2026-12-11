# Excel出力仕様

## 1. 概要

検索結果または詳細画面のデータをExcelファイル（.xlsx）として出力します。
テンプレートファイルは使用せず、openpyxlで動的に生成します。

## 2. Excel出力の制御

### 2.1 REPORT_DEFINITIONの設定項目

| 項目 | 型 | 必須 | デフォルト | 説明 |
|------|------|------|----------|------|
| EXCEL_ENABLED | CHAR(1) | × | '1' | Excel出力可否 (0:不可, 1:可) |
| EXCEL_FILENAME | VARCHAR2(200) | × | NULL | ダウンロードファイル名 |
| EXCEL_SHEET_NAME | VARCHAR2(100) | × | NULL | シート名 |

### 2.2 ファイル名の決定ロジック

```python
def generate_filename(report_def):
    if report_def['EXCEL_FILENAME']:
        # 設定がある場合: プレースホルダーを置換
        filename = report_def['EXCEL_FILENAME']
        filename = filename.replace('{date}', datetime.now().strftime('%Y%m%d'))
        filename = filename.replace('{datetime}', datetime.now().strftime('%Y%m%d_%H%M%S'))
        filename = filename.replace('{report_name}', report_def['REPORT_NAME'])
    else:
        # 設定がない場合: デフォルト
        filename = f"{report_def['REPORT_NAME']}_{datetime.now().strftime('%Y%m%d')}.xlsx"
    
    return filename
```

**例:**
```
設定値: "ユーザー一覧_{date}.xlsx"
→ 出力: "ユーザー一覧_20260618.xlsx"

設定値: "{report_name}_{datetime}.xlsx"
→ 出力: "タスク詳細照会_20260618_143025.xlsx"

設定値: NULL
→ 出力: "ユーザー一覧照会_20260618.xlsx"
```

### 2.3 シート名の決定ロジック

```python
def get_sheet_name(report_def):
    return report_def['EXCEL_SHEET_NAME'] or 'Sheet1'
```

## 3. Excel生成処理

### 3.1 基本的な構造

```
Row 1: ヘッダー行
  - 太字
  - 背景色: 薄いグレー (#DDDDDD)
  - 文字色: 黒
  - 中央揃え

Row 2～: データ行
  - 通常フォント
  - 背景色: 白
  - テキストは左寄せ、数値は右寄せ
```

### 3.2 実装例 (Python + openpyxl)

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime

class ExcelService:
    
    def export_to_excel(report_def, columns, data):
        """
        レポートデータをExcelファイルとして出力
        
        Args:
            report_def: REPORT_DEFINITIONのレコード（辞書形式）
            columns: カラム定義のリスト [{"name": "user_id", "label": "ユーザーID"}, ...]
            data: データのリスト [{"user_id": "U001", "user_name": "山田"}, ...]
        
        Returns:
            BytesIO: Excelファイルのバイナリデータ
        """
        from io import BytesIO
        
        # Workbook作成
        wb = Workbook()
        ws = wb.active
        ws.title = ExcelService.get_sheet_name(report_def)
        
        # ヘッダースタイル
        header_font = Font(bold=True)
        header_fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        # ヘッダー行を書き込み
        for col_idx, col_def in enumerate(columns, start=1):
            cell = ws.cell(row=1, column=col_idx)
            cell.value = col_def.get('label', col_def['name'])
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
        
        # データ行を書き込み
        for row_idx, record in enumerate(data, start=2):
            for col_idx, col_def in enumerate(columns, start=1):
                cell = ws.cell(row=row_idx, column=col_idx)
                col_name = col_def['name']
                cell.value = record.get(col_name)
                
                # 数値は右寄せ
                if isinstance(cell.value, (int, float)):
                    cell.alignment = Alignment(horizontal="right")
        
        # 列幅の自動調整
        for col_idx, col_def in enumerate(columns, start=1):
            column_letter = ws.cell(row=1, column=col_idx).column_letter
            max_length = len(str(col_def.get('label', col_def['name'])))
            
            # データから最大文字数を取得
            for record in data:
                value = str(record.get(col_def['name'], ''))
                max_length = max(max_length, len(value))
            
            # 列幅を設定 (最大50)
            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)
        
        # BytesIOに保存
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        return output
    
    @staticmethod
    def generate_filename(report_def):
        """ダウンロードファイル名を生成"""
        if report_def.get('EXCEL_FILENAME'):
            filename = report_def['EXCEL_FILENAME']
            filename = filename.replace('{date}', datetime.now().strftime('%Y%m%d'))
            filename = filename.replace('{datetime}', datetime.now().strftime('%Y%m%d_%H%M%S'))
            filename = filename.replace('{report_name}', report_def['REPORT_NAME'])
        else:
            filename = f"{report_def['REPORT_NAME']}_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        return filename
    
    @staticmethod
    def get_sheet_name(report_def):
        """シート名を取得"""
        return report_def.get('EXCEL_SHEET_NAME') or 'Sheet1'
```

## 4. Flaskでのダウンロード処理

```python
from flask import send_file

@app.route('/report/<report_id>/export')
def export_report(report_id):
    # レポート定義取得
    report_def = ReportService.get_report_definition(report_id)
    
    # Excel出力が無効な場合
    if report_def['EXCEL_ENABLED'] != '1':
        return "Excel出力は無効です", 403
    
    # 検索パラメータ取得（セッションまたはクエリパラメータ）
    search_params = get_search_params_from_request()
    
    # データ取得
    columns, data = ReportService.execute_search(report_id, search_params)
    
    # Excel生成
    excel_file = ExcelService.export_to_excel(report_def, columns, data)
    filename = ExcelService.generate_filename(report_def)
    
    # ダウンロード
    return send_file(
        excel_file,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename
    )
```

## 5. 画面UIの実装

### 5.1 検索結果画面

```html
<!-- 検索結果テーブルの上部 -->
<div class="d-flex justify-content-between mb-3">
    <div>
        検索結果: <strong>{{ result_count }}</strong> 件
    </div>
    <div>
        {% if report_def.EXCEL_ENABLED == '1' %}
        <a href="{{ url_for('export_report', report_id=report_def.REPORT_ID, **search_params) }}" 
           class="btn btn-success btn-sm">
            <i class="bi bi-file-earmark-excel"></i> Excel出力
        </a>
        {% endif %}
    </div>
</div>
```

### 5.2 詳細画面

```html
<!-- 詳細画面の上部 -->
<div class="d-flex justify-content-between mb-3">
    <div>
        <a href="{{ url_for('report_result', report_id=report_id) }}" class="btn btn-secondary btn-sm">
            <i class="bi bi-arrow-left"></i> 戻る
        </a>
    </div>
    <div>
        {% if report_def.EXCEL_ENABLED == '1' %}
        <a href="{{ url_for('export_report_detail', report_id=report_def.REPORT_ID, **key_params) }}" 
           class="btn btn-success btn-sm">
            <i class="bi bi-file-earmark-excel"></i> Excel出力
        </a>
        {% endif %}
    </div>
</div>
```

## 6. 出力例

### 6.1 生成されるExcelのイメージ

```
┌──────────┬──────────┬──────────────┬────────┬────────────┐
│ ユーザーID│ ユーザー名│ メールアドレス │ 所属    │ 作成日      │ ← 太字、グレー背景
├──────────┼──────────┼──────────────┼────────┼────────────┤
│ U001     │ 山田太郎  │ yamada@...   │ 1100000│ 2026-01-15 │
│ U002     │ 佐藤花子  │ sato@...     │ 1200000│ 2026-02-20 │
│ U003     │ 鈴木一郎  │ suzuki@...   │ 2310000│ 2026-03-10 │
└──────────┴──────────┴──────────────┴────────┴────────────┘
```

### 6.2 列幅の自動調整

- ヘッダー名とデータの長さから自動計算
- 最大幅は50文字（長すぎる場合の対策）
- 日本語も正しくカウント

## 7. 拡張性

将来的にテンプレート機能が必要になった場合:

1. REPORT_DEFINITIONに `EXCEL_TEMPLATE_PATH` カラムを追加
2. `ExcelService.export_with_template()` メソッドを追加
3. openpyxlで既存ファイルを読み込み、特定セルに値を埋め込む

現時点では実装不要。

## 8. 制限事項

- 最大行数: 特に制限なし（openpyxlの仕様に依存、通常100万行程度まで可能）
- 実用上の推奨: 10,000件程度まで（メモリ・処理時間の観点）
- 大量データの場合はページング推奨

## 9. 必要なライブラリ

```txt
openpyxl>=3.1.0
```

インストール:
```bash
pip install openpyxl
```
