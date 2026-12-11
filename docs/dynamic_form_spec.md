# 動的フォーム生成仕様

## 1. 概要

REPORT_DEFINITIONテーブルのSEARCH_ITEMS (JSON) に基づいて、検索画面のフォームを動的に生成します。

## 2. 検索項目タイプと入力コントロール

### 2.1 サポートする入力タイプ

| type | 表示コントロール | HTMLタグ | 備考 |
|------|-----------------|----------|------|
| text | テキストボックス | `<input type="text">` | 通常の文字列入力 |
| number | 数値入力 | `<input type="number">` | 数値のみ入力可 |
| date | 日付選択 | `<input type="date">` + Flatpickr | カレンダーから選択 |
| select | ドロップダウン | `<select>` | 選択肢から1つ選択 |
| textarea | 複数行テキスト | `<textarea>` | 長文入力用 |
| checkbox | チェックボックス | `<input type="checkbox">` | ON/OFF選択 |

### 2.2 各タイプの詳細仕様

#### 2.2.1 text (テキスト)

```json
{
    "name": "user_id",
    "label": "ユーザーID",
    "type": "text",
    "required": false,
    "default": "",
    "placeholder": "例: U12345",
    "maxlength": 50
}
```

**生成されるHTML:**
```html
<div class="mb-3">
    <label for="user_id" class="form-label">ユーザーID</label>
    <input type="text" class="form-control" id="user_id" name="user_id" 
           placeholder="例: U12345" maxlength="50">
</div>
```

#### 2.2.2 number (数値)

```json
{
    "name": "age",
    "label": "年齢",
    "type": "number",
    "required": false,
    "default": "",
    "min": 0,
    "max": 150
}
```

**生成されるHTML:**
```html
<div class="mb-3">
    <label for="age" class="form-label">年齢</label>
    <input type="number" class="form-control" id="age" name="age" 
           min="0" max="150">
</div>
```

#### 2.2.3 date (日付) ★重要

```json
{
    "name": "date_from",
    "label": "作成日From",
    "type": "date",
    "required": false,
    "default": "",
    "format": "Y-m-d"
}
```

**生成されるHTML:**
```html
<div class="mb-3">
    <label for="date_from" class="form-label">作成日From</label>
    <input type="text" class="form-control datepicker" id="date_from" name="date_from" 
           placeholder="YYYY-MM-DD" autocomplete="off">
</div>
```

**JavaScript (Flatpickr):**
```javascript
// Flatpickr でカレンダー選択を実現
flatpickr(".datepicker", {
    dateFormat: "Y-m-d",
    locale: "ja",
    allowInput: true,
    altInput: true,
    altFormat: "Y年m月d日"
});
```

**表示イメージ:**
- 入力欄をクリック → カレンダーがポップアップ表示
- 日付を選択 → `2026-06-18` 形式で入力
- 直接入力も可能

**Flatpickr の特徴:**
- 軽量 (10KB程度)
- 日本語対応
- レスポンシブ
- キーボード操作対応
- 無料・オープンソース

#### 2.2.4 select (ドロップダウン)

```json
{
    "name": "status",
    "label": "ステータス",
    "type": "select",
    "required": false,
    "default": "",
    "options": [
        {"value": "", "label": "--- 選択してください ---"},
        {"value": "NEW", "label": "新規"},
        {"value": "IN_PROGRESS", "label": "進行中"},
        {"value": "COMPLETED", "label": "完了"}
    ]
}
```

**生成されるHTML:**
```html
<div class="mb-3">
    <label for="status" class="form-label">ステータス</label>
    <select class="form-select" id="status" name="status">
        <option value="">--- 選択してください ---</option>
        <option value="NEW">新規</option>
        <option value="IN_PROGRESS">進行中</option>
        <option value="COMPLETED">完了</option>
    </select>
</div>
```

#### 2.2.5 textarea (複数行テキスト)

```json
{
    "name": "description",
    "label": "説明",
    "type": "textarea",
    "required": false,
    "rows": 5,
    "placeholder": "詳細な説明を入力してください"
}
```

**生成されるHTML:**
```html
<div class="mb-3">
    <label for="description" class="form-label">説明</label>
    <textarea class="form-control" id="description" name="description" 
              rows="5" placeholder="詳細な説明を入力してください"></textarea>
</div>
```

#### 2.2.6 checkbox (チェックボックス)

```json
{
    "name": "is_active",
    "label": "有効なもののみ",
    "type": "checkbox",
    "default": true
}
```

**生成されるHTML:**
```html
<div class="mb-3 form-check">
    <input type="checkbox" class="form-check-input" id="is_active" name="is_active" 
           value="1" checked>
    <label class="form-check-label" for="is_active">有効なもののみ</label>
</div>
```

## 3. 共通属性

全てのタイプで使用可能な共通属性:

| 属性 | 型 | 必須 | 説明 |
|------|------|------|------|
| name | string | ◯ | 項目名 (SQLバインド変数名と一致) |
| label | string | ◯ | 画面表示ラベル |
| type | string | ◯ | 入力タイプ (text/number/date/select/textarea/checkbox) |
| required | boolean | × | 必須入力フラグ (デフォルト: false) |
| default | any | × | デフォルト値 |
| placeholder | string | × | プレースホルダー文字列 |
| help_text | string | × | 入力項目の下に表示するヘルプテキスト |

## 4. バリデーション

### 4.1 フロントエンド (JavaScript)

- required=true の項目は未入力チェック
- type=number は数値チェック
- type=date は日付形式チェック (YYYY-MM-DD)
- 送信前に全項目をバリデーション

### 4.2 バックエンド (Python)

```python
def validate_search_params(search_items, params):
    """検索パラメータのバリデーション"""
    errors = []
    
    for item in search_items:
        name = item['name']
        value = params.get(name)
        
        # 必須チェック
        if item.get('required') and not value:
            errors.append(f"{item['label']} は必須入力です")
        
        # 型チェック
        if value and item['type'] == 'number':
            try:
                float(value)
            except ValueError:
                errors.append(f"{item['label']} は数値を入力してください")
        
        if value and item['type'] == 'date':
            try:
                datetime.strptime(value, '%Y-%m-%d')
            except ValueError:
                errors.append(f"{item['label']} は YYYY-MM-DD 形式で入力してください")
    
    return errors
```

## 5. フォーム生成のPython実装

```python
def generate_search_form_html(search_items):
    """SEARCH_ITEMS (JSON) から検索フォームHTMLを生成"""
    html = []
    
    for item in search_items:
        item_type = item.get('type', 'text')
        name = item['name']
        label = item['label']
        required = item.get('required', False)
        required_attr = 'required' if required else ''
        
        html.append(f'<div class="mb-3">')
        html.append(f'<label for="{name}" class="form-label">{label}')
        if required:
            html.append('<span class="text-danger">*</span>')
        html.append('</label>')
        
        if item_type == 'text':
            placeholder = item.get('placeholder', '')
            maxlength = item.get('maxlength', '')
            html.append(f'<input type="text" class="form-control" id="{name}" name="{name}" '
                       f'placeholder="{placeholder}" maxlength="{maxlength}" {required_attr}>')
        
        elif item_type == 'number':
            min_val = item.get('min', '')
            max_val = item.get('max', '')
            html.append(f'<input type="number" class="form-control" id="{name}" name="{name}" '
                       f'min="{min_val}" max="{max_val}" {required_attr}>')
        
        elif item_type == 'date':
            html.append(f'<input type="text" class="form-control datepicker" id="{name}" name="{name}" '
                       f'placeholder="YYYY-MM-DD" autocomplete="off" {required_attr}>')
        
        elif item_type == 'select':
            html.append(f'<select class="form-select" id="{name}" name="{name}" {required_attr}>')
            for option in item.get('options', []):
                html.append(f'<option value="{option["value"]}">{option["label"]}</option>')
            html.append('</select>')
        
        elif item_type == 'textarea':
            rows = item.get('rows', 3)
            placeholder = item.get('placeholder', '')
            html.append(f'<textarea class="form-control" id="{name}" name="{name}" '
                       f'rows="{rows}" placeholder="{placeholder}" {required_attr}></textarea>')
        
        elif item_type == 'checkbox':
            default = item.get('default', False)
            checked = 'checked' if default else ''
            html.append(f'<div class="form-check">')
            html.append(f'<input type="checkbox" class="form-check-input" id="{name}" name="{name}" '
                       f'value="1" {checked}>')
            html.append(f'<label class="form-check-label" for="{name}">{label}</label>')
            html.append('</div>')
        
        # ヘルプテキスト
        if item.get('help_text'):
            html.append(f'<small class="form-text text-muted">{item["help_text"]}</small>')
        
        html.append('</div>')
    
    return '\n'.join(html)
```

## 6. 管理画面でのJSON編集

### 6.1 CodeMirror 実装

```html
<!-- 管理画面: レポート定義編集 -->
<div class="mb-3">
    <label for="search_items" class="form-label">検索項目定義 (JSON)</label>
    <textarea id="search_items" name="search_items"></textarea>
    <small class="form-text text-muted">
        <a href="#" data-bs-toggle="modal" data-bs-target="#searchItemsHelpModal">
            JSON形式の記述方法を確認
        </a>
    </small>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/codemirror.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/mode/javascript/javascript.min.js"></script>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/codemirror.min.css">

<script>
var searchItemsEditor = CodeMirror.fromTextArea(document.getElementById("search_items"), {
    mode: {name: "javascript", json: true},
    lineNumbers: true,
    theme: "default",
    indentUnit: 4,
    tabSize: 4,
    lineWrapping: true,
    matchBrackets: true,
    autoCloseBrackets: true,
    lint: true
});

// フォーム送信時にエディタ内容を反映
document.querySelector('form').addEventListener('submit', function() {
    document.getElementById('search_items').value = searchItemsEditor.getValue();
});
</script>
```

### 6.2 JSONサンプルテンプレート

管理画面にテンプレート挿入ボタンを用意:

```javascript
function insertSearchItemsTemplate() {
    const template = [
        {
            "name": "item_id",
            "label": "項目ID",
            "type": "text",
            "required": false,
            "placeholder": "例: ITEM001"
        },
        {
            "name": "date_from",
            "label": "作成日From",
            "type": "date",
            "required": false
        },
        {
            "name": "status",
            "label": "ステータス",
            "type": "select",
            "required": false,
            "options": [
                {"value": "", "label": "--- 選択 ---"},
                {"value": "1", "label": "有効"},
                {"value": "0", "label": "無効"}
            ]
        }
    ];
    
    searchItemsEditor.setValue(JSON.stringify(template, null, 4));
}
```

## 7. 必要なライブラリ

### 7.1 フロントエンド (CDN)

```html
<!-- Bootstrap 5 -->
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>

<!-- Flatpickr (日付選択) -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/flatpickr/dist/flatpickr.min.css">
<script src="https://cdn.jsdelivr.net/npm/flatpickr"></script>
<script src="https://cdn.jsdelivr.net/npm/flatpickr/dist/l10n/ja.js"></script>

<!-- CodeMirror (管理画面のみ) -->
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/codemirror.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/codemirror.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/mode/javascript/javascript.min.js"></script>
```

### 7.2 バックエンド (requirements.txt)

```
Flask>=2.3.0
cx_Oracle>=8.3.0
openpyxl>=3.1.0
python-dotenv>=1.0.0
```

## 8. 画面イメージ例

### 検索画面の例

```
┌──────────────────────────────────────────┐
│  タスク検索                                │
├──────────────────────────────────────────┤
│  タスクID                                  │
│  ┌─────────────────────────────────┐    │
│  │ 例: TASK001                      │    │
│  └─────────────────────────────────┘    │
│                                          │
│  ステータス                                │
│  ┌─────────────────────────────────┐    │
│  │ --- 選択してください ---        ▼│    │
│  └─────────────────────────────────┘    │
│                                          │
│  作成日From                               │
│  ┌─────────────────────────────────┐    │
│  │ 2026-06-18                     📅│ ← カレンダーアイコン
│  └─────────────────────────────────┘    │
│                                          │
│  作成日To                                 │
│  ┌─────────────────────────────────┐    │
│  │ YYYY-MM-DD                     📅│    │
│  └─────────────────────────────────┘    │
│                                          │
│  [ 検索 ]  [ クリア ]                    │
└──────────────────────────────────────────┘
```

カレンダーをクリックすると:

```
┌──────────────────────────┐
│   2026年6月              │
├──────────────────────────┤
│ 日 月 火 水 木 金 土      │
│  1  2  3  4  5  6  7     │
│  8  9 10 11 12 13 14     │
│ 15 16 17 [18] 19 20 21   │ ← 18日が選択中
│ 22 23 24 25 26 27 28     │
│ 29 30                    │
├──────────────────────────┤
│ [ 今日 ]      [ クリア ]  │
└──────────────────────────┘
```

## 9. まとめ

- **date型** → Flatpickr でカレンダー選択UI
- **select型** → Bootstrap の form-select
- **text型** → 通常のテキストボックス
- 全て REPORT_DEFINITION の JSON定義から自動生成
- 管理者は CodeMirror でJSON編集
