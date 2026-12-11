# レポート照会システム アーキテクチャ設計

## 1. システム構成概要

### 1.1 技術スタック
- **フレームワーク**: Flask (Python 3.9+)
- **DBアクセス**: cx_Oracle
- **フロントエンド**: Jinja2テンプレート + Bootstrap 5 + jQuery
- **Excel出力**: openpyxl
- **認証**: Azure AD (既存genWFと同じ)
- **デプロイ**: Azure App Service (Linux)

### 1.2 プロジェクト構造

```
genReport/
├── app/
│   ├── __init__.py                 # Flaskアプリ初期化
│   ├── config.py                   # 設定管理 (環境別DB接続先等)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py             # DB接続管理
│   │   ├── user.py                 # ユーザー情報取得
│   │   └── report.py               # レポート定義・検索処理
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py                 # 認証関連
│   │   ├── report.py               # レポート照会
│   │   └── admin.py                # 管理画面
│   ├── services/
│   │   ├── __init__.py
│   │   ├── user_service.py         # ユーザー情報サービス
│   │   ├── report_service.py       # レポート実行サービス
│   │   ├── excel_service.py        # Excel出力サービス
│   │   └── access_control.py       # アクセス制御サービス
│   ├── templates/
│   │   ├── base.html               # ベーステンプレート
│   │   ├── index.html              # トップページ (メニュー)
│   │   ├── report/
│   │   │   ├── search.html         # 検索画面 (動的生成)
│   │   │   ├── result.html         # 検索結果一覧 (ステップ1)
│   │   │   └── detail.html         # 詳細画面 (ステップ2、テーブル形式)
│   │   └── admin/
│   │       ├── report_list.html    # レポート定義一覧
│   │       ├── report_form.html    # レポート定義編集
│   │       └── report_test.html    # SQL動作確認
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       ├── common.js
│   │       ├── report.js           # レポート照会用JS
│   │       └── admin.js            # 管理画面用JS
│   └── utils/
│       ├── __init__.py
│       ├── decorators.py           # デコレータ (認証, 権限チェック)
│       └── helpers.py              # ヘルパー関数
├── tests/
│   ├── __init__.py
│   ├── test_user_service.py
│   ├── test_report_service.py
│   └── test_access_control.py
├── docs/
│   ├── table_definition.sql        # テーブル定義
│   ├── architecture.md             # 本ドキュメント
│   └── api_spec.md                 # API仕様
├── requirements.txt
├── run.py                          # アプリ起動スクリプト
├── .env.example
└── README.md
```

## 2. データフロー

### 2.1 照会画面の流れ (ステップ1のみ)

```
[ユーザー] 
    ↓
[1. メニュー選択] (GET /report/menu)
    ↓ レポート一覧取得 (IS_DEVELOPMENT='0' かつ アクセス権チェック)
    ↓ ※管理者の場合は IS_DEVELOPMENT='1' も表示
    ↓
[2. 検索画面表示] (GET /report/<report_id>)
    ↓ REPORT_DEFINITION から検索項目定義を取得
    ↓ 動的にフォーム生成
    ↓
[3. 検索実行] (POST /report/<report_id>/search)
    ↓ バインド変数にユーザー入力をセット
    ↓ SEARCH_SQL 実行
    ↓ RESULT_COLUMNS に基づいて表示
    ↓
[4. Excel出力] (GET /report/<report_id>/export?params=...)
    ↓ 検索条件を再実行
    ↓ openpyxl でExcel生成
    ↓ ダウンロード
```

### 2.2 照会画面の流れ (ステップ1→ステップ2)

```
[ユーザー]
    ↓
[1-3. 検索実行] (同上)
    ↓
[4. 一覧から行選択] (GET /report/<report_id>/detail?key1=xxx&key2=yyy)
    ↓ DETAIL_KEY_COLUMNS で指定されたキーを取得
    ↓ DETAIL_SQL 実行 (テーブル形式のデータ取得)
    ↓ DETAIL_COLUMNS に基づいてテーブル表示
    ↓
[5. Excel出力] (詳細画面からも可能)
```

### 2.3 管理画面の流れ

```
[管理者] ※ ADMIN_USERS に登録されているユーザーのみアクセス可
    ↓
[1. レポート定義一覧] (GET /admin/reports)
    ↓ REPORT_DEFINITION から全件取得 (IS_DEVELOPMENT='1' も表示)
    ↓
[2. 新規作成/編集] (GET /admin/reports/new or /admin/reports/<report_id>/edit)
    ↓ フォーム表示 (JSON編集用エディタ付き)
    ↓ IS_DEVELOPMENT フラグの設定
    ↓
[3. 保存] (POST /admin/reports)
    ↓ バリデーション (SQLチェック含む)
    ↓ REPORT_DEFINITION に INSERT/UPDATE
    ↓
[4. SQL動作確認] (POST /admin/reports/test-sql)
    ↓ テスト実行 (トランザクションなし)
    ↓ 結果プレビュー
```

## 3. 主要コンポーネント設計

### 3.1 ユーザー情報管理 (user_service.py)

```python
class UserService:
    def get_user_info(user_id):
        """ユーザー情報と所属を取得"""
        # SQL: SELECT user_cd, user_name, shozoku, shozoku_name, department_main
        #      FROM e_imdb2_users
        #      WHERE NOT (shozoku='2310000' AND department_main=0)
        #      AND user_cd=:current_user_id
        # ※法務部兼務(shozoku='2310000' AND department_main=0)は除外される
        # ※取得されたレコードでshozoku='2310000'なら必ず法務部本務
        
    def get_user_shozoku_list(user_id):
        """ユーザーが選択可能な所属リストを返す"""
        # 返されるレコード全てが選択可能な所属
        # 法務部本務のみ、または他部署の本務・兼務
    
    def is_admin_user(user_id):
        """管理者かどうか判定 (ADMIN_USERSを参照)"""
        # ADMIN_USERS テーブルに存在するか確認
```

### 3.2 アクセス制御 (access_control.py)

```python
class AccessControl:
    def can_access_report(user_id, shozoku, report_def, is_admin=False):
        """レポートへのアクセス権をチェック"""
        # 開発中フラグのチェック: IS_DEVELOPMENT='1' の場合、管理者のみアクセス可
        if report_def['IS_DEVELOPMENT'] == '1' and not is_admin:
            return False
        
        # ACCESS_CONTROL, ALLOWED_SHOZOKU, ALLOWED_USERS を評価
        
    def filter_accessible_reports(user_id, shozoku_list, all_reports, is_admin=False):
        """ユーザーがアクセス可能なレポート一覧を返す"""
        # 一般ユーザー: IS_DEVELOPMENT='0' かつ アクセス権あり
        # 管理者: IS_DEVELOPMENT に関わらず アクセス権あり
```

### 3.3 レポート実行 (report_service.py)

```python
class ReportService:
    def get_report_definition(report_id):
        """REPORT_DEFINITION からレポート定義を取得"""
        
    def execute_search(report_id, search_params, user_context):
        """検索SQLを実行"""
        # バインド変数に user_id, shozoku 等を自動追加
        
    def execute_detail(report_id, key_params):
        """詳細SQLを実行"""
        
    def get_columns_from_result(cursor):
        """SQL実行結果からカラム情報を自動取得"""
        # cursor.description からカラム名を取得
        # RESULT_COLUMNS/DETAIL_COLUMNS が未設定の場合に使用
        return [{"name": col[0], "label": col[0]} for col in cursor.description]
        
    def merge_column_definitions(db_columns, json_columns):
        """DB取得カラムとJSON定義をマージ"""
        # JSON定義がある場合: JSON定義を優先
        # JSON定義がない場合: DB取得カラムを使用
        
    def validate_sql(sql, param_names):
        """SQL構文チェック (管理画面用)"""
```

### 3.4 Excel出力 (excel_service.py)

```python
class ExcelService:
    def export_to_excel(report_def, data, columns):
        """検索結果をExcel形式で出力（テンプレート不使用）"""
        # openpyxl を使用してExcelを新規作成
        # 1行目: ヘッダー（太字、背景色）
        # 2行目以降: データ
        # 自動列幅調整
        
    def generate_filename(report_def):
        """ダウンロードファイル名を生成"""
        # EXCEL_FILENAME が設定されている場合: それを使用
        # 未設定の場合: "{レポート名}_{YYYYMMDD}.xlsx"
        
    def get_sheet_name(report_def):
        """シート名を取得"""
        # EXCEL_SHEET_NAME が設定されている場合: それを使用
        # 未設定の場合: "Sheet1"
```

## 4. データベース設計の詳細

### 4.1 検索項目定義 (SEARCH_ITEMS) JSON形式

```json
[
    {
        "name": "user_id",
        "label": "ユーザーID",
        "type": "text",           // text, select, date, number
        "required": false,
        "default": "",
        "placeholder": "例: U12345",
        "options": []             // type=select の場合
    },
    {
        "name": "status",
        "label": "ステータス",
        "type": "select",
        "required": false,
        "options": [
            {"value": "1", "label": "有効"},
            {"value": "0", "label": "無効"}
        ]
    }
]
```

### 4.2 表示列定義 (RESULT_COLUMNS, DETAIL_COLUMNS) JSON形式

**省略可能**: NULLの場合、SQL実行結果のカラム名をそのまま使用

```json
[
    {
        "name": "user_id",       // SQLカラム名
        "label": "ユーザーID",    // 表示名 (省略時はnameを使用)
        "width": 150,            // ピクセル幅 (省略可)
        "align": "left"          // left, center, right (省略可、デフォルトleft)
    }
]
```

**自動取得の動作:**
```python
# RESULT_COLUMNS が NULL の場合
cursor.execute("SELECT user_id, user_name, email FROM users")
# → cursor.description から自動取得
# → [
#      {"name": "user_id", "label": "user_id"},
#      {"name": "user_name", "label": "user_name"},
#      {"name": "email", "label": "email"}
#    ]
```

**メリット:**
- シンプルなレポートは SQL だけ登録すればOK
- カラム名のカスタマイズが必要な場合のみ JSON を登録

### 4.3 SQL バインド変数の規約

- ユーザー入力: `:param_name` (SEARCH_ITEMS の name に対応)
- システム自動付与:
  - `:current_user_id` - ログインユーザーID
  - `:current_shozoku` - 選択中の所属

例:
```sql
SELECT * FROM T_TASKS 
WHERE created_by = :current_user_id 
  AND (status = :status OR :status IS NULL)
  AND (task_id = :task_id OR :task_id IS NULL)
```

## 5. セキュリティ対策

### 5.1 SQLインジェクション対策
- **必ずプリペアドステートメント (バインド変数) を使用**
- 管理画面でのSQL入力は管理者のみ
- SQL実行前のバリデーション

### 5.2 アクセス制御
- セッション管理: Flask標準セッション（署名付きCookie）
- 認証: Azure AD (genWF と同じ仕組み)
- レポートごとのアクセス権チェック (ACCESS_CONTROL, ALLOWED_SHOZOKU, ALLOWED_USERS)
- 開発中フラグによる表示制御 (IS_DEVELOPMENT='1' は管理者のみ表示)
- 管理画面は ADMIN_USERS に登録されたユーザーのみアクセス可
- 法務部は他の所属と同列に扱う (ALLOWED_SHOZOKUで制御)

### 5.3 その他
- CSRFトークン
- XSS対策 (テンプレート自動エスケープ)
- ログ記録 (アクセスログ、エラーログ)

## 6. 環境別設定

### 6.1 DB接続先

| 環境 | Oracle Host | TNS/Service Name |
|------|-------------|------------------|
| 開発 | com-dbdv | COMDB |
| Staging | com-dbdv | COMDB |
| Production | com-db | COMDB |

### 6.2 ユーザー情報取得の詳細

#### 6.2.1 基本SQL

```sql
SELECT user_cd, user_name, shozoku, shozoku_name, department_main
FROM e_imdb2_users
WHERE NOT (shozoku='2310000' AND department_main=0)
AND user_cd=:current_user_id
```

**カラム説明:**
- `user_cd`: ユーザーID (@domain除く)
- `user_name`: ユーザー名
- `shozoku`: 所属コード
- `shozoku_name`: 所属名称
- `department_main`: 本務/兼務フラグ (1=本務, 0=兼務)

**WHERE句の意味:**
- `NOT (shozoku='2310000' AND department_main=0)`: 法務部兼務を除外
  - 法務部本務 (2310000 AND department_main=1): 取得 ✓
  - 法務部兼務 (2310000 AND department_main=0): **除外** ✗
  - 他部署本務: 取得 ✓
  - 他部署兼務: 取得 ✓

#### 6.2.2 所属選択画面の実装

ユーザーが複数の所属を持つ場合（本務＋兼務）:

```python
# 取得例
user_shozoku_list = [
    {'shozoku': '1100000', 'shozoku_name': '総務部', 'department_main': 1},
    {'shozoku': '1200000', 'shozoku_name': '経理部', 'department_main': 0}
]

# → 画面で選択させる（ドロップダウン等）
# → セッションに選択した所属を保存
# → 各レポート照会時にこの所属でアクセス権をチェック
```

#### 6.2.3 アクセス制御の仕組み

取得された所属に基づいてアクセス制御を行います：

**ACCESS_CONTROL='ALL'**: 全ユーザーがアクセス可能

**ACCESS_CONTROL='SHOZOKU'**: ALLOWED_SHOZOKUに含まれる所属のみアクセス可能
```
例: ALLOWED_SHOZOKU='["2310000", "1100000"]'
→ 法務部(2310000)または総務部(1100000)のユーザーのみアクセス可
※法務部兼務はSQLで除外済みなので、法務部本務のみが対象
```

**ACCESS_CONTROL='USER'**: ALLOWED_USERSに含まれるユーザーのみアクセス可能
```
例: ALLOWED_USERS='["user001", "user002"]'
→ 指定されたユーザーのみアクセス可
```

### 6.3 環境変数 (.env)

```
FLASK_ENV=development
SECRET_KEY=xxxxx
ORACLE_HOST=com-dbdv
ORACLE_PORT=1521
ORACLE_SERVICE=COMDB
ORACLE_USER=xxxxx
ORACLE_PASSWORD=xxxxx
AZURE_AD_CLIENT_ID=xxxxx
AZURE_AD_CLIENT_SECRET=xxxxx
AZURE_AD_TENANT_ID=xxxxx
```

## 7. 画面イメージ

### 7.1 メニュー画面
- カテゴリ別にグループ化
- カード形式で表示
- アクセス可能なレポートのみ表示

### 7.2 検索画面
- 動的生成されるフォーム
- 検索ボタン、クリアボタン
- 結果は同一画面下部に表示

### 7.3 検索結果
- テーブル形式
- ソート機能
- ページング (100件ごと)
- Excel出力ボタン
- 詳細リンク (HAS_DETAIL=1 の場合)

### 7.4 詳細画面
- テーブル形式で表示 (DETAIL_SQL の実行結果)
- DETAIL_COLUMNS に基づいて列を表示
- 戻るボタン
- Excel出力ボタン

### 7.5 管理画面
- レポート定義一覧 (編集・削除・複製)
- レポート定義編集フォーム
  - 基本情報入力
  - JSON編集エリア (CodeMirror等)
  - SQL入力エリア (シンタックスハイライト)
  - SQLテスト実行ボタン

## 8. 実装優先順位

### Phase 1: 基盤構築
1. プロジェクト構造作成
2. DB接続、ユーザー情報取得
3. 認証・セッション管理
4. テーブル作成

### Phase 2: 照会機能 (コア)
1. メニュー画面
2. 検索画面 (動的生成)
3. 検索実行・結果表示 (ステップ1のみ)
4. Excel出力

### Phase 3: 照会機能 (拡張)
1. 詳細画面 (ステップ2)
2. アクセス制御実装
3. エラーハンドリング強化

### Phase 4: 管理機能
1. レポート定義一覧
2. レポート定義編集
3. SQLテスト機能
4. バリデーション強化

### Phase 5: 本番対応
1. ログ機能
2. パフォーマンスチューニング
3. Azure App Service デプロイ設定
4. ドキュメント整備

## 9. genWF からの流用可能要素

- Oracle接続処理
- ユーザー情報取得ロジック (nam_user_admin.e_imdb2_users)
- Azure AD認証
- 環境別設定管理
- デプロイスクリプト

## 10. 非機能要件

- **パフォーマンス**: 検索応答時間 3秒以内
- **可用性**: 99% (Azure App Service SLA準拠)
- **スケーラビリティ**: 同時アクセス50ユーザー
- **保守性**: コード規約遵守、ドキュメント整備
