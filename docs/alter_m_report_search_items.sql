-- ============================================================================
-- REPORT_DEFINITION テーブルの SEARCH_ITEMS カラムの用途変更
-- ============================================================================
-- 従来: JSON形式でフィールド定義を直接格納（CLOB）
-- 変更後: SEARCH_FIELD_DEFINITION.FIELD_ID をカンマ区切りで列挙（VARCHAR2）

-- 1. 一時カラムを追加
ALTER TABLE GENREPORT.REPORT_DEFINITION
ADD SEARCH_ITEMS_NEW VARCHAR2(1000);

-- 2. 既存データを一時カラムにコピー（既にカンマ区切りの場合のみ）
UPDATE GENREPORT.REPORT_DEFINITION
SET SEARCH_ITEMS_NEW = DBMS_LOB.SUBSTR(SEARCH_ITEMS, 1000, 1)
WHERE SEARCH_ITEMS IS NOT NULL;

-- 3. 古いカラムを削除
ALTER TABLE GENREPORT.REPORT_DEFINITION
DROP COLUMN SEARCH_ITEMS;

-- 4. 新しいカラムをリネーム
ALTER TABLE GENREPORT.REPORT_DEFINITION
RENAME COLUMN SEARCH_ITEMS_NEW TO SEARCH_ITEMS;

-- 5. カラムコメントの更新
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.SEARCH_ITEMS IS '検索フィールドID一覧 (カンマ区切り。例: user_shozoku,date_from,date_to。SEARCH_FIELD_DEFINITION.FIELD_ID を参照)';

-- 既存データの移行は不要（まだサンプルデータのみのため）
-- 本番運用中の場合は、既存の JSON 定義を SEARCH_FIELD_DEFINITION に登録してから、
-- SEARCH_ITEMS を FIELD_ID のカンマ区切りに変換するマイグレーションスクリプトが必要

-- ============================================================================
-- サンプルデータの修正例
-- ============================================================================

-- RPT001: ユーザー一覧照会
-- 従来: '[{"name": "user_id", ...}, {"name": "user_name", ...}]'
-- 変更後: 'user_id,user_name,user_shozoku'
UPDATE GENREPORT.REPORT_DEFINITION
SET SEARCH_ITEMS = 'user_id,user_name,user_shozoku'
WHERE REPORT_ID = 'RPT001';

-- RPT002: タスク詳細照会
-- 従来: '[{"name": "task_id", ...}, {"name": "status", ...}, ...]'
-- 変更後: 'task_id,task_status,date_from,date_to'
UPDATE GENREPORT.REPORT_DEFINITION
SET SEARCH_ITEMS = 'task_id,task_status,date_from,date_to'
WHERE REPORT_ID = 'RPT002';

COMMIT;
