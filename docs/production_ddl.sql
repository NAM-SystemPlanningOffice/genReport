-- ============================================================================
-- genReport 本番環境 Oracle オブジェクト作成DDL
-- ----------------------------------------------------------------------------
-- 接続先 : 本番 COMDB (com-db) / 実行ユーザー: GENREPORT (または DBA)
-- 対象   : GENREPORT スキーマ
--            1. REPORT_DEFINITION               レポート定義マスタ
--            2. SEARCH_FIELD_DEFINITION  検索フィールド定義マスタ
--            3. ADMIN_USERS           管理者マスタ (未作成の場合のみ作成)
--            4. ADMIN_AUDIT_LOG          管理画面操作ログ (追記のみ・主キーなし)
--            5. 初期データ (共通検索フィールド)
-- 前提   : 現行コードは各種フラグを 'Y'/'N' で扱う (migrations/001 適用後の状態)。
--          docs/table_definition*.sql の '0'/'1' 定義は古いため本ファイルを使用すること。
--          docs/alter_*.sql, migrations/001_*.sql は本番(新規構築)では実行不要。
-- 実行   : SQL*Plus / SQLcl で  @production_ddl.sql
-- ============================================================================
SET DEFINE OFF;
WHENEVER SQLERROR EXIT FAILURE ROLLBACK;

-- ============================================================================
-- 1. REPORT_DEFINITION: レポート定義マスタ
-- ============================================================================
CREATE TABLE GENREPORT.REPORT_DEFINITION (
    -- 基本情報
    REPORT_ID           VARCHAR2(50)    NOT NULL,
    REPORT_NAME         VARCHAR2(200)   NOT NULL,
    REPORT_DESCRIPTION  VARCHAR2(1000),
    CATEGORY            VARCHAR2(50),

    -- ステップ1: 検索画面定義
    SEARCH_DESCRIPTION  VARCHAR2(1000),
    SEARCH_ITEMS        VARCHAR2(1000),
    SEARCH_SQL          CLOB            NOT NULL,
    RESULT_COLUMNS      CLOB,

    -- ステップ2: 詳細画面定義 (オプション)
    HAS_DETAIL          CHAR(1)         DEFAULT 'N' NOT NULL,
    DETAIL_KEY_COLUMNS  VARCHAR2(500),
    DETAIL_SQL          CLOB,
    DETAIL_COLUMNS      CLOB,

    -- Excel出力設定
    EXCEL_ENABLED       CHAR(1)         DEFAULT 'Y' NOT NULL,
    EXCEL_FILENAME      VARCHAR2(200),
    EXCEL_SHEET_NAME    VARCHAR2(100),
    EXCEL_FORM_COLUMNS  VARCHAR2(500),

    -- アクセス制御
    ACCESS_CONTROL      VARCHAR2(20)    DEFAULT 'ALL' NOT NULL,
    ALLOWED_SHOZOKU     CLOB,
    ALLOWED_USERS       CLOB,

    -- 運用情報
    DISPLAY_ORDER       NUMBER(5)       DEFAULT 999,
    IS_ACTIVE           CHAR(1)         DEFAULT 'Y' NOT NULL,
    IS_DEVELOPMENT      CHAR(1)         DEFAULT 'N' NOT NULL,
    CREATED_BY          VARCHAR2(50),
    CREATED_AT          TIMESTAMP       DEFAULT SYSDATE,
    UPDATED_BY          VARCHAR2(50),
    UPDATED_AT          TIMESTAMP       DEFAULT SYSDATE,

    CONSTRAINT PK_REPORT_DEFINITION         PRIMARY KEY (REPORT_ID),
    CONSTRAINT CHK_HAS_DETAIL      CHECK (HAS_DETAIL IN ('Y', 'N')),
    CONSTRAINT CHK_EXCEL_ENABLED   CHECK (EXCEL_ENABLED IN ('Y', 'N')),
    CONSTRAINT CHK_ACCESS_CONTROL  CHECK (ACCESS_CONTROL IN ('ALL', 'SHOZOKU', 'USER')),
    CONSTRAINT CHK_IS_ACTIVE       CHECK (IS_ACTIVE IN ('Y', 'N')),
    CONSTRAINT CHK_IS_DEVELOPMENT  CHECK (IS_DEVELOPMENT IN ('Y', 'N'))
);

COMMENT ON TABLE  GENREPORT.REPORT_DEFINITION IS 'レポート定義マスタ';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.REPORT_ID          IS 'レポートID (一意識別子)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.REPORT_NAME        IS 'レポート名称';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.REPORT_DESCRIPTION IS 'レポート説明 (メニュー表示用)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.CATEGORY           IS 'カテゴリ (メニュー分類用)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.SEARCH_DESCRIPTION IS '検索画面説明';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.SEARCH_ITEMS       IS '検索フィールドID一覧 (カンマ区切り。例: user_shozoku,date_from,date_to。SEARCH_FIELD_DEFINITION.FIELD_ID を参照)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.SEARCH_SQL         IS '検索SQL (ステップ1)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.RESULT_COLUMNS     IS '検索結果表示列定義 (JSON形式: [{name, label, width, align}])。NULLの場合はSQL実行結果のカラム名をそのまま使用';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.HAS_DETAIL         IS '詳細画面有無 (N:なし, Y:あり)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.DETAIL_KEY_COLUMNS IS '詳細取得時のキー項目 (カンマ区切り)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.DETAIL_SQL         IS '詳細取得SQL (ステップ2)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.DETAIL_COLUMNS     IS '詳細画面表示列定義 (JSON形式: [{name, label, width, align}])。NULLの場合はSQL実行結果のカラム名をそのまま使用';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.EXCEL_ENABLED      IS 'Excel出力可否 (N:不可, Y:可)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.EXCEL_FILENAME     IS 'Excelファイル名 (省略時: レポート名_YYYYMMDD.xlsx)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.EXCEL_SHEET_NAME   IS 'Excelシート名 (省略時: Sheet1)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.EXCEL_FORM_COLUMNS IS '申請書の変更検知対象列 (カンマ区切り。例: amount,note)。NULLなら申請書ボタン非表示';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.ACCESS_CONTROL     IS 'アクセス制御タイプ (ALL:全員, SHOZOKU:所属, USER:ユーザー)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.ALLOWED_SHOZOKU    IS '許可所属リスト (JSON配列: ["2310000", "2320000"])';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.ALLOWED_USERS      IS '許可ユーザーリスト (JSON配列: ["user001", "user002"])';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.DISPLAY_ORDER      IS 'メニュー表示順序';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.IS_ACTIVE          IS '有効フラグ (N:無効, Y:有効)';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.IS_DEVELOPMENT     IS '開発中フラグ (N:本番公開, Y:開発中) - 開発中は管理者のみメニュー表示';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.CREATED_BY         IS '作成者';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.CREATED_AT         IS '作成日時';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.UPDATED_BY         IS '更新者';
COMMENT ON COLUMN GENREPORT.REPORT_DEFINITION.UPDATED_AT         IS '更新日時';

-- ============================================================================
-- 2. SEARCH_FIELD_DEFINITION: 検索フィールド定義マスタ
-- ============================================================================
CREATE TABLE GENREPORT.SEARCH_FIELD_DEFINITION (
    -- 基本情報
    FIELD_ID            VARCHAR2(50)    NOT NULL,
    FIELD_LABEL         VARCHAR2(100)   NOT NULL,
    FIELD_TYPE          VARCHAR2(20)    NOT NULL,
    FIELD_ORDER         NUMBER(5)       DEFAULT 0,

    -- 入力設定
    PLACEHOLDER         VARCHAR2(100),
    REQUIRED            CHAR(1)         DEFAULT 'N' NOT NULL,
    DEFAULT_VALUE       VARCHAR2(200),

    -- 選択肢定義 (プルダウン用)
    STATIC_OPTIONS      CLOB,
    DYNAMIC_SQL         CLOB,

    -- バリデーション
    VALIDATION_RULE     VARCHAR2(200),
    MIN_LENGTH          NUMBER(5),
    MAX_LENGTH          NUMBER(5),
    MIN_VALUE           NUMBER,
    MAX_VALUE           NUMBER,

    -- ヘルプ
    HELP_TEXT           VARCHAR2(500),

    -- 運用情報
    IS_ACTIVE           CHAR(1)         DEFAULT 'Y' NOT NULL,
    CREATED_BY          VARCHAR2(50),
    CREATED_AT          TIMESTAMP       DEFAULT SYSDATE,
    UPDATED_BY          VARCHAR2(50),
    UPDATED_AT          TIMESTAMP       DEFAULT SYSDATE,

    CONSTRAINT PK_SEARCH_FIELD_DEFINITION PRIMARY KEY (FIELD_ID),
    CONSTRAINT CHK_SF_FIELD_TYPE CHECK (FIELD_TYPE IN ('text', 'date', 'datetime', 'number', 'select', 'dynamic_select', 'textarea', 'checkbox')),
    CONSTRAINT CHK_SF_REQUIRED   CHECK (REQUIRED IN ('Y', 'N')),
    CONSTRAINT CHK_SF_IS_ACTIVE  CHECK (IS_ACTIVE IN ('Y', 'N'))
);

COMMENT ON TABLE  GENREPORT.SEARCH_FIELD_DEFINITION IS '検索フィールド定義マスタ - レポート照会で使用する検索項目を一元管理';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.FIELD_ID        IS 'フィールド識別子 (例: user_shozoku, date_from)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.FIELD_LABEL     IS '画面表示ラベル';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.FIELD_TYPE      IS 'フィールドタイプ (text/date/datetime/number/select/dynamic_select/textarea/checkbox)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.FIELD_ORDER     IS '表示順序 (同一レポート内での順序制御用)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.PLACEHOLDER     IS 'プレースホルダー (入力欄に表示するヒント)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.REQUIRED        IS '必須フラグ (N:任意, Y:必須)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.DEFAULT_VALUE   IS 'デフォルト値 (画面初期表示時の値)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.STATIC_OPTIONS  IS '固定プルダウンの選択肢 (JSON配列: [{"value":"01","label":"選択肢1"}])';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.DYNAMIC_SQL     IS '動的プルダウン用SQL (SELECT value, label FROM ... 形式。バインド変数: :user_cd, :shozoku, :shozoku_name, :department_main が利用可能)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.VALIDATION_RULE IS 'バリデーションルール (正規表現等)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.MIN_LENGTH      IS '最小文字数';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.MAX_LENGTH      IS '最大文字数';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.MIN_VALUE       IS '最小値 (数値型の場合)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.MAX_VALUE       IS '最大値 (数値型の場合)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.HELP_TEXT       IS 'ヘルプテキスト (フィールド説明)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.IS_ACTIVE       IS '有効フラグ (N:無効, Y:有効)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.CREATED_BY      IS '作成者';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.CREATED_AT      IS '作成日時';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.UPDATED_BY      IS '更新者';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.UPDATED_AT      IS '更新日時';

-- ============================================================================
-- 3. ADMIN_USERS: 管理者マスタ
--    アプリは user_id と IS_ACTIVE = 'Y' のみ参照する (管理画面アクセス判定)。
--    本番に既に存在する場合は何もしない (ORA-00955 を回避)。
--    ※ 既存テーブルを流用する場合は USER_ID / IS_ACTIVE 列があることを事前確認すること。
-- ============================================================================
DECLARE
    v_cnt NUMBER;
BEGIN
    SELECT COUNT(*) INTO v_cnt
      FROM all_tables
     WHERE owner = 'GENREPORT' AND table_name = 'ADMIN_USERS';

    IF v_cnt = 0 THEN
        EXECUTE IMMEDIATE '
            CREATE TABLE GENREPORT.ADMIN_USERS (
                USER_ID     VARCHAR2(50)  NOT NULL,
                USER_NAME   VARCHAR2(100),
                IS_ACTIVE   CHAR(1)       DEFAULT ''Y'' NOT NULL,
                CREATED_BY  VARCHAR2(50),
                CREATED_AT  TIMESTAMP     DEFAULT SYSDATE,
                UPDATED_BY  VARCHAR2(50),
                UPDATED_AT  TIMESTAMP     DEFAULT SYSDATE,
                CONSTRAINT PK_ADMIN_USERS PRIMARY KEY (USER_ID),
                CONSTRAINT CHK_AU_IS_ACTIVE CHECK (IS_ACTIVE IN (''Y'', ''N''))
            )';
        EXECUTE IMMEDIATE 'COMMENT ON TABLE GENREPORT.ADMIN_USERS IS ''管理者マスタ''';
        EXECUTE IMMEDIATE 'COMMENT ON COLUMN GENREPORT.ADMIN_USERS.USER_ID IS ''ユーザーID (e_imdb2_users.user_cd)''';
        EXECUTE IMMEDIATE 'COMMENT ON COLUMN GENREPORT.ADMIN_USERS.USER_NAME IS ''ユーザー名 (e_imdb2_users.user_name)''';
        EXECUTE IMMEDIATE 'COMMENT ON COLUMN GENREPORT.ADMIN_USERS.IS_ACTIVE IS ''有効フラグ (N:無効, Y:有効)''';
        DBMS_OUTPUT.PUT_LINE('ADMIN_USERS を作成しました');
    ELSE
        DBMS_OUTPUT.PUT_LINE('ADMIN_USERS は既に存在します (スキップ)');
    END IF;
END;
/

-- 初期管理者 (必要に応じて編集して実行)
-- INSERT INTO GENREPORT.ADMIN_USERS (USER_ID, IS_ACTIVE, CREATED_BY) VALUES ('<管理者のuser_cd>', 'Y', 'SYSTEM');

-- ============================================================================
-- 4. ADMIN_AUDIT_LOG: 管理画面操作ログ
-- ============================================================================
CREATE TABLE GENREPORT.ADMIN_AUDIT_LOG (
    USER_ID             VARCHAR2(50)    NOT NULL,
    USER_NAME           VARCHAR2(100),
    OPERATION_TYPE      VARCHAR2(20)    NOT NULL,
    TABLE_NAME          VARCHAR2(50),
    RECORD_ID           VARCHAR2(100),
    OPERATION_DETAIL    VARCHAR2(4000 BYTE),
    OPERATION_TIMESTAMP TIMESTAMP       DEFAULT SYSTIMESTAMP NOT NULL
);
COMMENT ON TABLE GENREPORT.ADMIN_AUDIT_LOG IS '管理画面操作ログ';

-- ============================================================================
-- 5. 初期データ: 共通検索フィールド
--    user_shozoku は法務コンプライアンス部(2310000)の兼務を除外する仕様
--    (CLAUDE.md「ユーザー情報」参照)。不要なら本節を削除すること。
-- ============================================================================
INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER, PLACEHOLDER, REQUIRED, DYNAMIC_SQL, HELP_TEXT, CREATED_BY
) VALUES (
    'user_shozoku', '所属', 'dynamic_select', 10, '所属を選択してください', 'N',
    'SELECT DISTINCT shozoku AS value, shozoku_name AS label
FROM nam_user_admin.e_imdb2_users
WHERE user_cd = :user_cd
  AND NOT (shozoku = ''2310000'' AND department_main = 0)
ORDER BY shozoku',
    'ログインユーザーの所属（本務・兼務）から選択', 'SYSTEM'
);

INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER, PLACEHOLDER, REQUIRED, MAX_LENGTH, HELP_TEXT, CREATED_BY
) VALUES (
    'user_id', 'ユーザーID', 'text', 20, 'ユーザーIDを入力', 'N', 50, 'ユーザーIDで検索（部分一致）', 'SYSTEM'
);

INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER, PLACEHOLDER, REQUIRED, MAX_LENGTH, HELP_TEXT, CREATED_BY
) VALUES (
    'user_name', 'ユーザー名', 'text', 30, 'ユーザー名を入力', 'N', 100, 'ユーザー名で検索（部分一致）', 'SYSTEM'
);

INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER, PLACEHOLDER, REQUIRED, HELP_TEXT, CREATED_BY
) VALUES (
    'date_from', '対象日From', 'date', 40, 'YYYY-MM-DD', 'N', '検索対象の開始日', 'SYSTEM'
);

INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER, PLACEHOLDER, REQUIRED, HELP_TEXT, CREATED_BY
) VALUES (
    'date_to', '対象日To', 'date', 50, 'YYYY-MM-DD', 'N', '検索対象の終了日', 'SYSTEM'
);

COMMIT;

-- ============================================================================
-- 6. 権限確認 (必要な場合のみ DBA が実行)
--    アプリは GENREPORT ユーザーで接続し、以下を参照する:
--      nam_user_admin.e_imdb2_users への SELECT 権限 (接続ユーザー変更に伴い付与が必要)
--    REPORT_DEFINITION の SEARCH_SQL / DETAIL_SQL / DYNAMIC_SQL で参照する各レポート対象表にも
--    GENREPORT からの SELECT 権限が必要。
-- GRANT SELECT ON nam_user_admin.e_imdb2_users TO genreport;
-- ============================================================================

-- ============================================================================
-- 7. 作成結果確認
-- ============================================================================
SELECT table_name FROM all_tables
 WHERE owner = 'GENREPORT' AND table_name IN ('REPORT_DEFINITION', 'SEARCH_FIELD_DEFINITION', 'ADMIN_USERS')
 ORDER BY table_name;

SELECT table_name, constraint_name, constraint_type FROM all_constraints
 WHERE owner = 'GENREPORT' AND table_name IN ('REPORT_DEFINITION', 'SEARCH_FIELD_DEFINITION', 'ADMIN_USERS')
 ORDER BY table_name, constraint_name;
