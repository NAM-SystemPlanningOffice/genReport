# レポート照会システム (genReport)

システム関係の各種データ参照ツール

## 概要

- 参照対象は設定情報をOracleDBに追加することにより柔軟に追加できる設計
- Azure App Service (Linux) 上でPythonのFlaskで構築
- データベース駆動の動的レポート生成システム

## 主な機能

### A. 照会画面
- 参照対象により検索項目、出力項目等の画面フォーマットが動的に変化
- ステップ1（検索→表示）とステップ2（一覧→詳細）の2パターンに対応
- Excel出力機能
- ログインユーザーのID、所属による検索
- 所属、ユーザーによるメニュー表示制限

### B. 管理画面
- レポート定義の登録・編集・削除
- 検索項目定義、SQL、表示列定義の管理
- SQLの動作確認機能
- アクセス制御設定

### C. ユーザー情報管理
- Oracle DB (COMDB) からユーザー・所属情報を取得
- 本務・兼務の管理
- 法務部兼務は法務部としての照会不可

## 技術スタック

- **Python**: 3.13
- **Webフレームワーク**: Flask 3.0.0
- **データベース**: Oracle DB (python-oracledb 3.3.0 thin mode)
- **Excel出力**: openpyxl 3.1.2
- **フロントエンド**: Bootstrap 5, Flatpickr, CodeMirror
- **認証**: Azure AD
- **デプロイ**: Azure App Service (Linux)

## セットアップ

### 1. 環境準備

```bash
# Python 3.13のインストール（事前に実施）

# 仮想環境作成
python -m venv venv

# 仮想環境有効化 (Windows)
venv\Scripts\activate

# 仮想環境有効化 (Linux/Mac)
source venv/bin/activate

# パッケージインストール
pip install -r requirements.txt
```

### 2. 環境変数設定

`.env.example` をコピーして `.env` を作成し、必要な値を設定

```bash
cp .env.example .env
```

`.env` の編集:
```
FLASK_ENV=development
SECRET_KEY=your-secret-key

ORACLE_DSN=com-dbdv:1521/COMDB
ORACLE_USER=NAM_TASK
ORACLE_PASSWORD=your-password

# Azure AD設定
AZURE_AD_CLIENT_ID=your-client-id
AZURE_AD_CLIENT_SECRET=your-client-secret
AZURE_AD_TENANT_ID=your-tenant-id
```

### 3. データベース初期化

```bash
# テーブル作成
# docs/table_definition.sql を実行
```

### 4. アプリケーション起動

```bash
python run.py
```

ブラウザで `http://localhost:5000` にアクセス

## ディレクトリ構造

```
genReport/
├── app/
│   ├── __init__.py           # Flaskアプリ初期化
│   ├── config.py             # 設定管理
│   ├── models/               # データモデル
│   │   ├── database.py       # DB接続
│   │   ├── user.py           # ユーザー情報
│   │   └── report.py         # レポート定義
│   ├── routes/               # ルーティング
│   │   ├── auth.py           # 認証
│   │   ├── main.py           # メイン
│   │   ├── report.py         # レポート照会
│   │   └── admin.py          # 管理画面
│   ├── services/             # ビジネスロジック
│   │   ├── user_service.py
│   │   ├── report_service.py
│   │   ├── excel_service.py
│   │   └── access_control.py
│   ├── templates/            # HTMLテンプレート
│   ├── static/               # 静的ファイル
│   └── utils/                # ユーティリティ
├── docs/                     # ドキュメント
├── tests/                    # テスト
├── requirements.txt          # 依存パッケージ
├── run.py                    # 起動スクリプト
└── README.md
```

## 開発

### テスト実行

```bash
pytest
```

### コード整形

```bash
black app/
```

### Linter実行

```bash
flake8 app/
```

## デプロイ (Azure App Service)

### 環境別設定

- **開発**: `FLASK_ENV=development`, DB: com-dbdv
- **Staging**: `FLASK_ENV=staging`, DB: com-dbdv
- **本番**: `FLASK_ENV=production`, DB: com-db

### デプロイ手順

詳細は別途デプロイドキュメント参照（genWFと同様）

## ライセンス

社内利用限定
