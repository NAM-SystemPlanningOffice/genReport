# データベースマイグレーション

## 概要

このディレクトリには、データベーススキーマやデータの変更を管理するマイグレーションスクリプトが格納されています。

## マイグレーション一覧

### 001: フラグ値の変更 ('1'/'0' → 'Y'/'N')

**実行順序:**
1. チェック制約削除
2. データ値変更
3. 新しいチェック制約追加
4. カラムコメント更新

**対象テーブル:**
- `M_REPORT`
- `M_REPORT_SEARCH_FIELD`

**変更内容:**

| テーブル | カラム | 変更前 | 変更後 |
|---------|--------|--------|--------|
| M_REPORT | HAS_DETAIL | '1'/'0' | 'Y'/'N' |
| M_REPORT | EXCEL_ENABLED | '1'/'0' | 'Y'/'N' |
| M_REPORT | IS_ACTIVE | '1'/'0' | 'Y'/'N' |
| M_REPORT | IS_DEVELOPMENT | '1'/'0' | 'Y'/'N' |
| M_REPORT_SEARCH_FIELD | REQUIRED | '1'/'0' | 'Y'/'N' |
| M_REPORT_SEARCH_FIELD | IS_ACTIVE | '1'/'0' | 'Y'/'N' |

**実行方法:**

```bash
# SQL*Plus で実行
sqlplus username/password@database @migrations/001_migrate_flags_to_yn.sql

# または Oracle SQL Developer で実行
# ファイルを開いて「スクリプトとして実行」(F5)
```

**ロールバック方法:**

```bash
sqlplus username/password@database @migrations/001_rollback_flags_to_10.sql
```

## 実行手順

### 開発環境

1. データベース接続情報を確認
   ```
   ホスト: com-dbdv
   データベース: COMDB
   スキーマ: nam_task
   ```

2. マイグレーションスクリプトを実行
   ```bash
   cd c:\Users\ootagaki\claude1\genReport
   sqlplus nam_task/password@com-dbdv/COMDB @migrations/001_migrate_flags_to_yn.sql
   ```

3. 実行結果を確認
   - スクリプトは自動的に変更件数を表示します
   - 最後に各フラグの値と件数が表示されます
   - チェック制約が正しく作成されたことを確認します

4. アプリケーションを再起動して動作確認

### Staging環境

同様の手順で Staging環境でも実行します。
```
ホスト: com-dbdv
```

### Production環境

**注意: 本番環境では必ず以下の手順を守ってください**

1. **事前バックアップ**
   ```sql
   CREATE TABLE M_REPORT_BACKUP AS SELECT * FROM M_REPORT;
   CREATE TABLE M_REPORT_SEARCH_FIELD_BACKUP AS SELECT * FROM M_REPORT_SEARCH_FIELD;
   ```

2. メンテナンスウィンドウを設定

3. マイグレーション実行
   ```bash
   sqlplus nam_task/password@com-db/COMDB @migrations/001_migrate_flags_to_yn.sql
   ```

4. アプリケーションを再起動

5. 動作確認

6. 問題があればロールバック
   ```bash
   sqlplus nam_task/password@com-db/COMDB @migrations/001_rollback_flags_to_10.sql
   ```

## マイグレーションスクリプトの仕組み

### 正しい実行順序の重要性

このマイグレーションは以下の順序で実行されます：

```
1. チェック制約削除
   ↓
2. データ値変更 (1/0 → Y/N)
   ↓
3. 新しいチェック制約追加 (Y/N用)
   ↓
4. カラムコメント更新
```

**なぜこの順序が重要か：**

- ❌ **誤った順序（データ変更→制約削除）**: 既存の制約が `IN ('0', '1')` のままなので、'Y'/'N'への変更が制約違反になる
- ✅ **正しい順序（制約削除→データ変更→制約追加）**: 制約がない状態でデータを変更できる

### トランザクション管理

- 全ての変更は1つのトランザクションで実行されます
- エラーが発生した場合、自動的に全ての変更がロールバックされます
- 成功した場合のみコミットされます

## トラブルシューティング

### エラーが発生した場合

スクリプトは自動的にロールバックされます（EXCEPTION句で処理）。

エラーメッセージを確認して、以下を確認してください：
- データベース接続は正常か
- 必要な権限があるか（ALTER TABLE, UPDATE, COMMENT権限）
- テーブルがロックされていないか
- 他のセッションがトランザクション中でないか

### よくあるエラー

1. **ORA-02443: Cannot drop constraint - nonexistent constraint**
   - 問題なし。スクリプトは制約が存在しない場合もスキップして続行します

2. **ORA-02290: check constraint violated**
   - 既存のチェック制約が削除されていない可能性があります
   - ロールバックして再実行してください

3. **ORA-00001: unique constraint violated**
   - 既に 'Y'/'N' に変換済みの可能性があります
   - 確認クエリで現在の状態を確認してください

### 実行状態の確認

現在のデータ値とチェック制約を確認：

```sql
-- データ値確認
SELECT HAS_DETAIL, COUNT(*) FROM M_REPORT GROUP BY HAS_DETAIL;
SELECT IS_ACTIVE, COUNT(*) FROM M_REPORT GROUP BY IS_ACTIVE;

-- チェック制約確認
SELECT constraint_name, search_condition 
FROM user_constraints
WHERE table_name = 'M_REPORT' 
  AND constraint_name LIKE 'CHK%';
```

## 注意事項

1. **必ず開発環境で先にテストしてください**
2. **本番環境では必ずバックアップを取ってください**
3. **マイグレーション実行中はアプリケーションを停止してください**
4. **ロールバックスクリプトも準備してください**
5. **チェック制約の存在を前提にしないでください（スクリプトはどちらの状態からでも実行可能）**

## マイグレーション記録

| 日付 | 環境 | バージョン | 実行者 | 結果 | 備考 |
|------|------|-----------|--------|------|------|
| 2026-06-19 | 開発 | 001 | - | - | - |
| | Staging | 001 | - | - | - |
| | Production | 001 | - | - | - |
