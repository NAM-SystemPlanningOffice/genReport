-- ============================================================================
-- レポート照会システム テーブル定義
-- ============================================================================

-- ============================================================================
-- REPORT_DEFINITION: レポート定義マスタ
-- 各種照会機能の定義を管理するテーブル
-- ============================================================================
CREATE TABLE GENREPORT.REPORT_DEFINITION (
    -- 基本情報
    REPORT_ID           VARCHAR2(50)    PRIMARY KEY,        -- レポートID (一意識別子)
    REPORT_NAME         VARCHAR2(200)   NOT NULL,           -- レポート名称
    REPORT_DESCRIPTION  VARCHAR2(1000),                     -- レポート説明（メニュー表示用）
    CATEGORY            VARCHAR2(50),                       -- カテゴリ (メニュー分類用)

    -- ステップ1: 検索画面定義
    SEARCH_DESCRIPTION  VARCHAR2(1000),                     -- 検索画面説明
    SEARCH_ITEMS        VARCHAR2(1000),                     -- 検索フィールドID一覧 (カンマ区切り)
    SEARCH_SQL          CLOB            NOT NULL,           -- 検索SQL (ステップ1)
    RESULT_COLUMNS      CLOB,                               -- 検索結果表示列定義 (JSON形式、省略時はSQL結果から自動取得)

    -- ステップ2: 詳細画面定義 (オプション)
    HAS_DETAIL          CHAR(1)         DEFAULT '0',        -- 詳細画面有無 (0:なし, 1:あり)
    DETAIL_KEY_COLUMNS  VARCHAR2(500),                      -- 詳細取得時のキー項目 (カンマ区切り)
    DETAIL_SQL          CLOB,                               -- 詳細取得SQL (ステップ2)
    DETAIL_COLUMNS      CLOB,                               -- 詳細表示列定義 (JSON形式)

    -- Excel出力設定
    EXCEL_ENABLED       CHAR(1)         DEFAULT '1',        -- Excel出力可否 (0:不可, 1:可)
    EXCEL_FILENAME      VARCHAR2(200),                      -- Excelファイル名 (省略時: レポート名_YYYYMMDD.xlsx)
    EXCEL_SHEET_NAME    VARCHAR2(100),                      -- Excelシート名 (省略時: Sheet1)
    EXCEL_FORM_COLUMNS  VARCHAR2(500),                      -- 申請書の変更検知対象列 (カンマ区切り。NULLなら申請書ボタン非表示)

    -- アクセス制御
    ACCESS_CONTROL      VARCHAR2(20)    DEFAULT 'ALL',      -- アクセス制御タイプ (ALL:全員, SHOZOKU:所属, USER:ユーザー)
    ALLOWED_SHOZOKU     CLOB,                               -- 許可所属リスト (JSON配列)
    ALLOWED_USERS       CLOB,                               -- 許可ユーザーリスト (JSON配列)

    -- 運用情報
    DISPLAY_ORDER       NUMBER(5)       DEFAULT 999,        -- メニュー表示順序
    IS_ACTIVE           CHAR(1)         DEFAULT '1',        -- 有効フラグ (0:無効, 1:有効)
    IS_DEVELOPMENT      CHAR(1)         DEFAULT '0',        -- 開発中フラグ (0:本番公開, 1:開発中)
    CREATED_BY          VARCHAR2(50),                       -- 作成者
    CREATED_AT          TIMESTAMP       DEFAULT SYSDATE,    -- 作成日時
    UPDATED_BY          VARCHAR2(50),                       -- 更新者
    UPDATED_AT          TIMESTAMP       DEFAULT SYSDATE,    -- 更新日時

    CONSTRAINT CHK_HAS_DETAIL CHECK (HAS_DETAIL IN ('0', '1')),
    CONSTRAINT CHK_EXCEL_ENABLED CHECK (EXCEL_ENABLED IN ('0', '1')),
    CONSTRAINT CHK_ACCESS_CONTROL CHECK (ACCESS_CONTROL IN ('ALL', 'SHOZOKU', 'USER')),
    CONSTRAINT CHK_IS_ACTIVE CHECK (IS_ACTIVE IN ('0', '1')),
    CONSTRAINT CHK_IS_DEVELOPMENT CHECK (IS_DEVELOPMENT IN ('0', '1'))
);

COMMENT ON TABLE GENREPORT.REPORT_DEFINITION IS 'レポート定義マスタ';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.REPORT_ID IS 'レポートID (一意識別子)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.REPORT_NAME IS 'レポート名称';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.SEARCH_ITEMS IS '検索フィールドID一覧 (カンマ区切り。例: user_shozoku,date_from,date_to。SEARCH_FIELD_DEFINITION.FIELD_ID を参照)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.RESULT_COLUMNS IS '検索結果表示列定義 (JSON形式: [{name, label, width, align}])。NULLの場合はSQL実行結果のカラム名をそのまま使用';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.HAS_DETAIL IS '詳細画面有無 (0:なし, 1:あり)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.DETAIL_KEY_COLUMNS IS '詳細取得時のキー項目 (カンマ区切り)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.DETAIL_COLUMNS IS '詳細画面表示列定義 (JSON形式: [{name, label, width, align}])。NULLの場合はSQL実行結果のカラム名をそのまま使用';
-- 既存環境への追加 (申請書機能):
-- ALTER TABLE GENREPORT.REPORT_DEFINITION ADD (EXCEL_FORM_COLUMNS VARCHAR2(500));
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.EXCEL_FORM_COLUMNS IS '申請書の変更検知対象列 (カンマ区切り。例: amount,note)。NULLなら申請書ボタン非表示';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.ACCESS_CONTROL IS 'アクセス制御タイプ (ALL:全員, SHOZOKU:所属, USER:ユーザー)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.ALLOWED_SHOZOKU IS '許可所属リスト (JSON配列: ["2310000", "2320000"])';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.ALLOWED_USERS IS '許可ユーザーリスト (JSON配列: ["user001", "user002"])';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.IS_DEVELOPMENT IS '開発中フラグ (0:本番公開, 1:開発中) - 開発中は管理者のみメニュー表示';

-- ============================================================================
-- ADMIN_USERS: 管理者マスタ (既存テーブルを使用)
-- ============================================================================
-- このテーブルは既に存在しているため、CREATE文は不要
-- 管理画面へのアクセス権限チェックに使用
-- 想定構造:
--   USER_ID VARCHAR2(50) - ユーザーID
--   USER_NAME VARCHAR2(100) - ユーザー名
--   (その他のカラムは既存定義に従う)