-- ========================================
-- マイグレーション: フラグを '1'/'0' から 'Y'/'N' に変更
-- 作成日: 2026-06-19
-- 実行順序: 1.制約削除 → 2.データ変更 → 3.制約追加 → 4.コメント更新
-- ========================================

SET SERVEROUTPUT ON SIZE UNLIMITED;

DECLARE
    v_count NUMBER;
BEGIN
    DBMS_OUTPUT.PUT_LINE('========================================');
    DBMS_OUTPUT.PUT_LINE('マイグレーション開始: フラグ値変更 (1/0 → Y/N)');
    DBMS_OUTPUT.PUT_LINE('========================================');
    DBMS_OUTPUT.PUT_LINE('');

    -- ========================================
    -- ステップ1: 既存のチェック制約を削除
    -- ========================================
    DBMS_OUTPUT.PUT_LINE('ステップ1: チェック制約削除');
    DBMS_OUTPUT.PUT_LINE('----------------------------------------');

    -- M_REPORT
    BEGIN
        EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT DROP CONSTRAINT CHK_HAS_DETAIL';
        DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.CHK_HAS_DETAIL 削除');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -2443 THEN
                DBMS_OUTPUT.PUT_LINE('  - M_REPORT.CHK_HAS_DETAIL 存在しません（スキップ）');
            ELSE
                RAISE;
            END IF;
    END;

    BEGIN
        EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT DROP CONSTRAINT CHK_EXCEL_ENABLED';
        DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.CHK_EXCEL_ENABLED 削除');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -2443 THEN
                DBMS_OUTPUT.PUT_LINE('  - M_REPORT.CHK_EXCEL_ENABLED 存在しません（スキップ）');
            ELSE
                RAISE;
            END IF;
    END;

    BEGIN
        EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT DROP CONSTRAINT CHK_IS_ACTIVE';
        DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.CHK_IS_ACTIVE 削除');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -2443 THEN
                DBMS_OUTPUT.PUT_LINE('  - M_REPORT.CHK_IS_ACTIVE 存在しません（スキップ）');
            ELSE
                RAISE;
            END IF;
    END;

    BEGIN
        EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT DROP CONSTRAINT CHK_IS_DEVELOPMENT';
        DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.CHK_IS_DEVELOPMENT 削除');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -2443 THEN
                DBMS_OUTPUT.PUT_LINE('  - M_REPORT.CHK_IS_DEVELOPMENT 存在しません（スキップ）');
            ELSE
                RAISE;
            END IF;
    END;

    -- M_REPORT_SEARCH_FIELD
    BEGIN
        EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT_SEARCH_FIELD DROP CONSTRAINT CHK_SF_REQUIRED';
        DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT_SEARCH_FIELD.CHK_SF_REQUIRED 削除');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -2443 THEN
                DBMS_OUTPUT.PUT_LINE('  - M_REPORT_SEARCH_FIELD.CHK_SF_REQUIRED 存在しません（スキップ）');
            ELSE
                RAISE;
            END IF;
    END;

    BEGIN
        EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT_SEARCH_FIELD DROP CONSTRAINT CHK_SF_IS_ACTIVE';
        DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT_SEARCH_FIELD.CHK_SF_IS_ACTIVE 削除');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -2443 THEN
                DBMS_OUTPUT.PUT_LINE('  - M_REPORT_SEARCH_FIELD.CHK_SF_IS_ACTIVE 存在しません（スキップ）');
            ELSE
                RAISE;
            END IF;
    END;

    -- ========================================
    -- ステップ2: データ値を変更 (1/0 → Y/N)
    -- ========================================
    DBMS_OUTPUT.PUT_LINE('');
    DBMS_OUTPUT.PUT_LINE('ステップ2: データ値変更');
    DBMS_OUTPUT.PUT_LINE('----------------------------------------');
    DBMS_OUTPUT.PUT_LINE('M_REPORT テーブル:');

    -- M_REPORT.HAS_DETAIL
    UPDATE M_REPORT SET HAS_DETAIL = 'Y' WHERE HAS_DETAIL = '1';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - HAS_DETAIL: ' || v_count || ' 行を ''1'' → ''Y'' に変更');

    UPDATE M_REPORT SET HAS_DETAIL = 'N' WHERE HAS_DETAIL = '0';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - HAS_DETAIL: ' || v_count || ' 行を ''0'' → ''N'' に変更');

    -- M_REPORT.EXCEL_ENABLED
    UPDATE M_REPORT SET EXCEL_ENABLED = 'Y' WHERE EXCEL_ENABLED = '1';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - EXCEL_ENABLED: ' || v_count || ' 行を ''1'' → ''Y'' に変更');

    UPDATE M_REPORT SET EXCEL_ENABLED = 'N' WHERE EXCEL_ENABLED = '0';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - EXCEL_ENABLED: ' || v_count || ' 行を ''0'' → ''N'' に変更');

    -- M_REPORT.IS_ACTIVE
    UPDATE M_REPORT SET IS_ACTIVE = 'Y' WHERE IS_ACTIVE = '1';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - IS_ACTIVE: ' || v_count || ' 行を ''1'' → ''Y'' に変更');

    UPDATE M_REPORT SET IS_ACTIVE = 'N' WHERE IS_ACTIVE = '0';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - IS_ACTIVE: ' || v_count || ' 行を ''0'' → ''N'' に変更');

    -- M_REPORT.IS_DEVELOPMENT
    UPDATE M_REPORT SET IS_DEVELOPMENT = 'Y' WHERE IS_DEVELOPMENT = '1';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - IS_DEVELOPMENT: ' || v_count || ' 行を ''1'' → ''Y'' に変更');

    UPDATE M_REPORT SET IS_DEVELOPMENT = 'N' WHERE IS_DEVELOPMENT = '0';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - IS_DEVELOPMENT: ' || v_count || ' 行を ''0'' → ''N'' に変更');

    DBMS_OUTPUT.PUT_LINE('');
    DBMS_OUTPUT.PUT_LINE('M_REPORT_SEARCH_FIELD テーブル:');

    -- M_REPORT_SEARCH_FIELD.REQUIRED
    UPDATE M_REPORT_SEARCH_FIELD SET REQUIRED = 'Y' WHERE REQUIRED = '1';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - REQUIRED: ' || v_count || ' 行を ''1'' → ''Y'' に変更');

    UPDATE M_REPORT_SEARCH_FIELD SET REQUIRED = 'N' WHERE REQUIRED = '0';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - REQUIRED: ' || v_count || ' 行を ''0'' → ''N'' に変更');

    -- M_REPORT_SEARCH_FIELD.IS_ACTIVE
    UPDATE M_REPORT_SEARCH_FIELD SET IS_ACTIVE = 'Y' WHERE IS_ACTIVE = '1';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - IS_ACTIVE: ' || v_count || ' 行を ''1'' → ''Y'' に変更');

    UPDATE M_REPORT_SEARCH_FIELD SET IS_ACTIVE = 'N' WHERE IS_ACTIVE = '0';
    v_count := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('  - IS_ACTIVE: ' || v_count || ' 行を ''0'' → ''N'' に変更');

    -- ========================================
    -- ステップ3: 新しいチェック制約を追加 (Y/N用)
    -- ========================================
    DBMS_OUTPUT.PUT_LINE('');
    DBMS_OUTPUT.PUT_LINE('ステップ3: チェック制約追加 (Y/N用)');
    DBMS_OUTPUT.PUT_LINE('----------------------------------------');

    -- M_REPORT
    EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT ADD CONSTRAINT CHK_HAS_DETAIL CHECK (HAS_DETAIL IN (''Y'', ''N''))';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.CHK_HAS_DETAIL (Y/N)');

    EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT ADD CONSTRAINT CHK_EXCEL_ENABLED CHECK (EXCEL_ENABLED IN (''Y'', ''N''))';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.CHK_EXCEL_ENABLED (Y/N)');

    EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT ADD CONSTRAINT CHK_IS_ACTIVE CHECK (IS_ACTIVE IN (''Y'', ''N''))';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.CHK_IS_ACTIVE (Y/N)');

    EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT ADD CONSTRAINT CHK_IS_DEVELOPMENT CHECK (IS_DEVELOPMENT IN (''Y'', ''N''))';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.CHK_IS_DEVELOPMENT (Y/N)');

    -- M_REPORT_SEARCH_FIELD
    EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT_SEARCH_FIELD ADD CONSTRAINT CHK_SF_REQUIRED CHECK (REQUIRED IN (''Y'', ''N''))';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT_SEARCH_FIELD.CHK_SF_REQUIRED (Y/N)');

    EXECUTE IMMEDIATE 'ALTER TABLE M_REPORT_SEARCH_FIELD ADD CONSTRAINT CHK_SF_IS_ACTIVE CHECK (IS_ACTIVE IN (''Y'', ''N''))';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT_SEARCH_FIELD.CHK_SF_IS_ACTIVE (Y/N)');

    -- ========================================
    -- ステップ4: カラムコメント更新
    -- ========================================
    DBMS_OUTPUT.PUT_LINE('');
    DBMS_OUTPUT.PUT_LINE('ステップ4: カラムコメント更新');
    DBMS_OUTPUT.PUT_LINE('----------------------------------------');

    -- M_REPORT
    EXECUTE IMMEDIATE 'COMMENT ON COLUMN M_REPORT.HAS_DETAIL IS ''詳細画面有無 (N:なし, Y:あり)''';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.HAS_DETAIL');

    EXECUTE IMMEDIATE 'COMMENT ON COLUMN M_REPORT.EXCEL_ENABLED IS ''Excel出力可否 (N:不可, Y:可)''';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.EXCEL_ENABLED');

    EXECUTE IMMEDIATE 'COMMENT ON COLUMN M_REPORT.IS_ACTIVE IS ''有効フラグ (N:無効, Y:有効)''';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.IS_ACTIVE');

    EXECUTE IMMEDIATE 'COMMENT ON COLUMN M_REPORT.IS_DEVELOPMENT IS ''開発中フラグ (N:本番公開, Y:開発中) - 開発中は管理者のみメニュー表示''';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT.IS_DEVELOPMENT');

    -- M_REPORT_SEARCH_FIELD
    EXECUTE IMMEDIATE 'COMMENT ON COLUMN M_REPORT_SEARCH_FIELD.REQUIRED IS ''必須フラグ (N:任意, Y:必須)''';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT_SEARCH_FIELD.REQUIRED');

    EXECUTE IMMEDIATE 'COMMENT ON COLUMN M_REPORT_SEARCH_FIELD.IS_ACTIVE IS ''有効フラグ (N:無効, Y:有効)''';
    DBMS_OUTPUT.PUT_LINE('  ✓ M_REPORT_SEARCH_FIELD.IS_ACTIVE');

    -- コミット
    COMMIT;

    DBMS_OUTPUT.PUT_LINE('');
    DBMS_OUTPUT.PUT_LINE('========================================');
    DBMS_OUTPUT.PUT_LINE('マイグレーション完了');
    DBMS_OUTPUT.PUT_LINE('========================================');

EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('');
        DBMS_OUTPUT.PUT_LINE('========================================');
        DBMS_OUTPUT.PUT_LINE('エラー発生: ' || SQLERRM);
        DBMS_OUTPUT.PUT_LINE('========================================');
        DBMS_OUTPUT.PUT_LINE('全ての変更をロールバックしました。');
        RAISE;
END;
/

-- ========================================
-- 確認クエリ
-- ========================================
PROMPT;
PROMPT ========================================
PROMPT 変更結果確認
PROMPT ========================================
PROMPT;
PROMPT [データ値確認]
SELECT
    'M_REPORT' AS TABLE_NAME,
    'HAS_DETAIL' AS COLUMN_NAME,
    HAS_DETAIL AS VALUE,
    COUNT(*) AS COUNT
FROM M_REPORT
GROUP BY HAS_DETAIL
UNION ALL
SELECT 'M_REPORT', 'EXCEL_ENABLED', EXCEL_ENABLED, COUNT(*) FROM M_REPORT GROUP BY EXCEL_ENABLED
UNION ALL
SELECT 'M_REPORT', 'IS_ACTIVE', IS_ACTIVE, COUNT(*) FROM M_REPORT GROUP BY IS_ACTIVE
UNION ALL
SELECT 'M_REPORT', 'IS_DEVELOPMENT', IS_DEVELOPMENT, COUNT(*) FROM M_REPORT GROUP BY IS_DEVELOPMENT
UNION ALL
SELECT 'M_REPORT_SEARCH_FIELD', 'REQUIRED', REQUIRED, COUNT(*) FROM M_REPORT_SEARCH_FIELD GROUP BY REQUIRED
UNION ALL
SELECT 'M_REPORT_SEARCH_FIELD', 'IS_ACTIVE', IS_ACTIVE, COUNT(*) FROM M_REPORT_SEARCH_FIELD GROUP BY IS_ACTIVE
ORDER BY TABLE_NAME, COLUMN_NAME, VALUE;

PROMPT;
PROMPT [チェック制約確認]
SELECT
    constraint_name,
    table_name,
    search_condition
FROM user_constraints
WHERE constraint_type = 'C'
  AND table_name IN ('M_REPORT', 'M_REPORT_SEARCH_FIELD')
  AND constraint_name LIKE 'CHK%'
ORDER BY table_name, constraint_name;
