# 検索フィールド機能 - 実装ガイド

## 概要

検索フィールド定義を一元管理し、複数のレポートで再利用可能にする機能を実装しました。

## 主な変更点

### 1. 新規テーブル: SEARCH_FIELD_DEFINITION

検索フィールドの定義を一元管理するマスタテーブルです。

**主要カラム:**
- `FIELD_ID`: フィールド識別子（例: user_shozoku, date_from）
- `FIELD_TYPE`: フィールドタイプ（text/date/number/select/dynamic_select/textarea/checkbox）
- `STATIC_OPTIONS`: 固定プルダウンの選択肢（JSON配列）
- `DYNAMIC_SQL`: 動的プルダウン用SQL（バインド変数利用可）

**動的SQLで利用可能なバインド変数:**
- `:user_cd` - ログインユーザーID
- `:shozoku` - 選択された所属コード
- `:shozoku_name` - 選択された所属名
- `:department_main` - 本務/兼務フラグ

### 2. REPORT_DEFINITION テーブルの SEARCH_ITEMS の用途変更

**従来:**
```json
[{"name": "user_id", "label": "ユーザーID", "type": "text", "required": false}]
```

**変更後:**
```
user_id,user_name,date_from,date_to
```

カンマ区切りのフィールドID列挙形式に変更されました。

### 3. 新規Pythonモジュール

#### app/models/search_field.py
- `SearchField.get_fields_by_ids()` - 複数フィールド定義取得
- `SearchField.get_dynamic_options()` - 動的プルダウン選択肢取得
- CRUD操作（create/update/delete）

#### app/routes/admin.py（追加機能）
- `/admin/fields` - フィールド一覧
- `/admin/fields/new` - フィールド新規作成
- `/admin/fields/<field_id>/edit` - フィールド編集
- `/admin/fields/<field_id>/delete` - フィールド削除

#### app/routes/report.py（追加エンドポイント）
- `/report/api/field/<field_id>/options` - 動的プルダウンAPI（AJAX用）

### 4. テンプレート

#### 新規作成
- `app/templates/admin/field_list.html` - フィールド一覧
- `app/templates/admin/field_form.html` - フィールド作成・編集

#### 修正
- `app/templates/admin/report_form.html` - SEARCH_ITEMSの入力形式変更
- `app/templates/report/search.html` - 動的フィールド表示対応

## 使用方法

### 1. 検索フィールドの作成

管理画面 → 検索フィールド管理 → 新規作成

**固定プルダウンの例:**
```json
[
    {"value": "NEW", "label": "新規"},
    {"value": "IN_PROGRESS", "label": "進行中"},
    {"value": "COMPLETED", "label": "完了"}
]
```

**動的プルダウンの例（ログインユーザーの所属）:**
```sql
SELECT DISTINCT shozoku AS value, shozoku_name AS label
FROM nam_user_admin.e_imdb2_users
WHERE user_cd = :user_cd
  AND NOT (shozoku = '2310000' AND department_main = 0)
ORDER BY shozoku
```

### 2. レポートへの適用

レポート定義の「検索フィールドID一覧」に、カンマ区切りでフィールドIDを指定：

```
user_shozoku,date_from,date_to,task_status
```

フィールドは定義順に表示されます。

### 3. バリデーション

フィールド定義で以下のバリデーションが自動適用されます：
- 必須入力チェック
- 数値型の最小値・最大値チェック
- 文字列の最小・最大文字数チェック
- 正規表現パターンマッチング

## マイグレーション手順

### 開発環境（初期セットアップ）

1. テーブル作成：
```bash
sqlplus user/pass@db @docs/table_definition_search_field.sql
```

2. SEARCH_ITEMS用途変更：
```bash
sqlplus user/pass@db @docs/alter_m_report_search_items.sql
```

### 本番環境（既存データがある場合）

既存のREPORT_DEFINITIONレコードがある場合は、以下の手順でマイグレーションしてください：

1. 既存のSEARCH_ITEMS（JSON）から共通フィールドを抽出
2. SEARCH_FIELD_DEFINITIONにフィールド定義を登録
3. 各レポートのSEARCH_ITEMSを新形式（カンマ区切り）に変換

## サンプルデータ

`docs/table_definition_search_field.sql` に以下のサンプルフィールドが含まれています：

- `user_shozoku` - 所属（動的プルダウン）
- `user_id` - ユーザーID（テキスト）
- `user_name` - ユーザー名（テキスト）
- `date_from` - 対象日From（日付）
- `date_to` - 対象日To（日付）
- `task_status` - ステータス（固定プルダウン）
- `task_id` - タスクID（テキスト）

## トラブルシューティング

### 動的プルダウンが表示されない

1. `SEARCH_FIELD_DEFINITION.DYNAMIC_SQL` のSQLが正しいか確認
2. バインド変数が正しく指定されているか確認
3. ユーザーコンテキストが正しく渡されているか確認

### フィールドが表示されない

1. `REPORT_DEFINITION.SEARCH_ITEMS` のフィールドIDが正しいか確認
2. フィールドの `IS_ACTIVE` が '1' になっているか確認
3. フィールドIDのスペルミスがないか確認

## 今後の拡張案

- フィールド定義のインポート・エクスポート機能
- フィールドグループ機能（関連フィールドをまとめて管理）
- 条件付き表示機能（あるフィールドの値により他フィールドの表示を制御）
- フィールド定義のバージョン管理
