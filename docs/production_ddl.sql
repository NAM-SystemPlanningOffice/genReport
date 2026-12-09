-- ============================================================================
-- genReport 本番環境 Oracle オブジェクト作成DDL
-- ----------------------------------------------------------------------------
-- 接続先 : 本番 COMDB (com-db) / 実行ユーザー: NAM_TASK (または DBA)
-- 対象   : nam_task スキーマ
--            1. M_REPORT               レポート定義マスタ
--            2. M_REPORT_SEARCH_FIELD  検索フィールド定義マスタ
--            3. M_ADMIN_USER           管理者マスタ (未作成の場合のみ作成)
--            4. 初期データ (共通検索フィールド)
-- 前提   : 現行コードは各種フラグを 'Y'/'N' で扱う (migrations/001 適用後の状態)。
--          docs/table_definition*.sql の '0'/'1' 定義は古いため本ファイルを使用すること。
--          docs/alter_*.sql, migrations/001_*.sql は本番(新規構築)では実行不要。
-- 実行   : SQL*Plus / SQLcl で  @production_ddl.sql
-- ============================================================================
SET DEFINE OFF;
WHENEVER SQLERROR EXIT FAILURE ROLLBACK;

-- ============================================================================
-- 1. M_REPORT: レポート定義マスタ
-- ============================================================================
CREATE TABLE nam_task.M_REPORT (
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

    CONSTRAINT PK_M_REPORT         PRIMARY KEY (REPORT_ID),
    CONSTRAINT CHK_HAS_DETAIL      CHECK (HAS_DETAIL IN ('Y', 'N')),
    CONSTRAINT CHK_EXCEL_ENABLED   CHECK (EXCEL_ENABLED IN ('Y', 'N')),
    CONSTRAINT CHK_ACCESS_CONTROL  CHECK (ACCESS_CONTROL IN ('ALL', 'SHOZOKU', 'USER')),
    CONSTRAINT CHK_IS_ACTIVE       CHECK (IS_ACTIVE IN ('Y', 'N')),
    CONSTRAINT CHK_IS_DEVELOPMENT  CHECK (IS_DEVELOPMENT IN ('Y', 'N'))
);

COMMENT ON TABLE  nam_task.M_REPORT IS 'レポート定義マスタ';
COMMENT ON COLUMN nam_task.M_REPORT.REPORT_ID          IS 'レポートID (一意識別子)';
COMMENT ON COLUMN nam_task.M_REPORT.REPORT_NAME        IS 'レポート名称';
COMMENT ON COLUMN nam_task.M_REPORT.REPORT_DESCRIPTION IS 'レポート説明 (メニュー表示用)';
COMMENT ON COLUMN nam_task.M_REPORT.CATEGORY           IS 'カテゴリ (メニュー分類用)';
COMMENT ON COLUMN nam_task.M_REPORT.SEARCH_DESCRIPTION IS '検索画面説明';
COMMENT ON COLUMN nam_task.M_REPORT.SEARCH_ITEMS       IS '検索フィールドID一覧 (カンマ区切り。例: user_shozoku,date_from,date_to。M_REPORT_SEARCH_FIELD.FIELD_ID を参照)';
COMMENT ON COLUMN nam_task.M_REPORT.SEARCH_SQL         IS '検索SQL (ステップ1)';
COMMENT ON COLUMN nam_task.M_REPORT.RESULT_COLUMNS     IS '検索結果表示列定義 (JSON形式: [{name, label, width, align}])。NULLの場合はSQL実行結果のカラム名をそのまま使用';
COMMENT ON COLUMN nam_task.M_REPORT.HAS_DETAIL         IS '詳細画面有無 (N:なし, Y:あり)';
COMMENT ON COLUMN nam_task.M_REPORT.DETAIL_KEY_COLUMNS IS '詳細取得時のキー項目 (カンマ区切り)';
COMMENT ON COLUMN nam_task.M_REPORT.DETAIL_SQL         IS '詳細取得SQL (ステップ2)';
COMMENT ON COLUMN nam_task.M_REPORT.DETAIL_COLUMNS     IS '詳細画面表示列定義 (JSON形式: [{name, label, width, align}])。NULLの場合はSQL実行結果のカラム名をそのまま使用';
COMMENT ON COLUMN nam_task.M_REPORT.EXCEL_ENABLED      IS 'Excel出力可否 (N:不可, Y:可)';
COMMENT ON COLUMN nam_task.M_REPORT.EXCEL_FILENAME     IS 'Excelファイル名 (省略時: レポート名_YYYYMMDD.xlsx)';
COMMENT ON COLUMN nam_task.M_REPORT.EXCEL_SHEET_NAME   IS 'Excelシート名 (省略時: Sheet1)';
COMMENT ON COLUMN nam_task.M_REPORT.EXCEL_FORM_COLUMNS IS '申請書の変更検知対象列 (カンマ区切り。例: amount,note)。NULLなら申請書ボタン非表示';
COMMENT ON COLUMN nam_task.M_REPORT.ACCESS_CONTROL     IS 'アクセス制御タイプ (ALL:全員, SHOZOKU:所属, USER:ユーザー)';
COMMENT ON COLUMN nam_task.M_REPORT.ALLOWED_SHOZOKU    IS '許可所属リスト (JSON配列: ["2310000", "2320000"])';
COMMENT ON COLUMN nam_task.M_REPORT.ALLOWED_USERS      IS '許可ユーザーリスト (JSON配列: ["user001", "user002"])';
COMMENT ON COLUMN nam_task.M_REPORT.DISPLAY_ORDER      IS 'メニュー表示順序';
COMMENT ON COLUMN nam_task.M_REPORT.IS_ACTIVE          IS '有効フラグ (N:無効, Y:有効)';
COMMENT ON COLUMN nam_task.M_REPORT.IS_DEVELOPMENT     IS '開発中フラグ (N:本番公開, Y:開発中) - 開発中は管理者のみメニュー表示';
COMMENT ON COLUMN nam_task.M_REPORT.CREATED_BY         IS '作成者';
COMMENT ON COLUMN nam_task.M_REPORT.CREATED_AT         IS '作成日時';
COMMENT ON COLUMN nam_task.M_REPORT.UPDATED_BY         IS '更新者';
COMMENT ON COLUMN nam_task.M_REPORT.UPDATED_AT         IS '更新日時';

-- ============================================================================
-- 2. M_REPORT_SEARCH_FIELD: 検索フィールド定義マスタ
-- ============================================================================
CREATE TABLE nam_task.M_REPORT_SEARCH_FIELD (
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

    CONSTRAINT PK_M_REPORT_SEARCH_FIELD PRIMARY KEY (FIELD_ID),
    CONSTRAINT CHK_SF_FIELD_TYPE CHECK (FIELD_TYPE IN ('text', 'date', 'datetime', 'number', 'select', 'dynamic_select', 'textarea', 'checkbox')),
    CONSTRAINT CHK_SF_REQUIRED   CHECK (REQUIRED IN ('Y', 'N')),
    CONSTRAINT CHK_SF_IS_ACTIVE  CHECK (IS_ACTIVE IN ('Y', 'N'))
);

COMMENT ON TABLE  nam_task.M_REPORT_SEARCH_FIELD IS '検索フィールド定義マスタ - レポート照会で使用する検索項目を一元管理';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.FIELD_ID        IS 'フィールド識別子 (例: user_shozoku, date_from)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.FIELD_LABEL     IS '画面表示ラベル';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.FIELD_TYPE      IS 'フィールドタイプ (text/date/datetime/number/select/dynamic_select/textarea/checkbox)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.FIELD_ORDER     IS '表示順序 (同一レポート内での順序制御用)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.PLACEHOLDER     IS 'プレースホルダー (入力欄に表示するヒント)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.REQUIRED        IS '必須フラグ (N:任意, Y:必須)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.DEFAULT_VALUE   IS 'デフォルト値 (画面初期表示時の値)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.STATIC_OPTIONS  IS '固定プルダウンの選択肢 (JSON配列: [{"value":"01","label":"選択肢1"}])';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.DYNAMIC_SQL     IS '動的プルダウン用SQL (SELECT value, label FROM ... 形式。バインド変数: :user_cd, :shozoku, :shozoku_name, :department_main が利用可能)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.VALIDATION_RULE IS 'バリデーションルール (正規表現等)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.MIN_LENGTH      IS '最小文字数';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.MAX_LENGTH      IS '最大文字数';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.MIN_VALUE       IS '最小値 (数値型の場合)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.MAX_VALUE       IS '最大値 (数値型の場合)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.HELP_TEXT       IS 'ヘルプテキスト (フィールド説明)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.IS_ACTIVE       IS '有効フラグ (N:無効, Y:有効)';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.CREATED_BY      IS '作成者';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.CREATED_AT      IS '作成日時';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.UPDATED_BY      IS '更新者';
COMMENT ON COLUMN nam_task.M_REPORT_SEARCH_FIELD.UPDATED_AT      IS '更新日時';

-- ============================================================================
-- 3. M_ADMIN_USER: 管理者マスタ
--    アプリは user_id と IS_ACTIVE = 'Y' のみ参照する (管理画面アクセス判定)。
--    本番に既に存在する場合は何もしない (ORA-00955 を回避)。
--    ※ 既存テーブルを流用する場合は USER_ID / IS_ACTIVE 列があることを事前確認すること。
-- ============================================================================
DECLARE
    v_cnt NUMBER;
BEGIN
    SELECT COUNT(*) INTO v_cnt
      FROM all_tables
     WHERE owner = 'NAM_TASK' AND table_name = 'M_ADMIN_USER';

    IF v_cnt = 0 THEN
        EXECUTE IMMEDIATE '
            CREATE TABLE nam_task.M_ADMIN_USER (
                USER_ID     VARCHAR2(50)  NOT NULL,
                IS_ACTIVE   CHAR(1)       DEFAULT ''Y'' NOT NULL,
                CREATED_BY  VARCHAR2(50),
                CREATED_AT  TIMESTAMP     DEFAULT SYSDATE,
                UPDATED_BY  VARCHAR2(50),
                UPDATED_AT  TIMESTAMP     DEFAULT SYSDATE,
                CONSTRAINT PK_M_ADMIN_USER PRIMARY KEY (USER_ID),
                CONSTRAINT CHK_AU_IS_ACTIVE CHECK (IS_ACTIVE IN (''Y'', ''N''))
            )';
        EXECUTE IMMEDIATE 'COMMENT ON TABLE nam_task.M_ADMIN_USER IS ''管理者マスタ''';
        EXECUTE IMMEDIATE 'COMMENT ON COLUMN nam_task.M_ADMIN_USER.USER_ID IS ''ユーザーID (e_imdb2_users.user_cd)''';
        EXECUTE IMMEDIATE 'COMMENT ON COLUMN nam_task.M_ADMIN_USER.IS_ACTIVE IS ''有効フラグ (N:無効, Y:有効)''';
        DBMS_OUTPUT.PUT_LINE('M_ADMIN_USER を作成しました');
    ELSE
        DBMS_OUTPUT.PUT_LINE('M_ADMIN_USER は既に存在します (スキップ)');
    END IF;
END;
/

-- 初期管理者 (必要に応じて編集して実行)
-- INSERT INTO nam_task.M_ADMIN_USER (USER_ID, IS_ACTIVE, CREATED_BY) VALUES ('<管理者のuser_cd>', 'Y', 'SYSTEM');

-- ============================================================================
-- 4. 初期データ: 共通検索フィールド
--    user_shozoku は法務コンプライアンス部(2310000)の兼務を除外する仕様
--    (CLAUDE.md「ユーザー情報」参照)。不要なら本節を削除すること。
-- ============================================================================
INSERT INTO nam_task.M_REPORT_SEARCH_FIELD (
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

INSERT INTO nam_task.M_REPORT_SEARCH_FIELD (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER, PLACEHOLDER, REQUIRED, MAX_LENGTH, HELP_TEXT, CREATED_BY
) VALUES (
    'user_id', 'ユーザーID', 'text', 20, 'ユーザーIDを入力', 'N', 50, 'ユーザーIDで検索（部分一致）', 'SYSTEM'
);

INSERT INTO nam_task.M_REPORT_SEARCH_FIELD (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER, PLACEHOLDER, REQUIRED, MAX_LENGTH, HELP_TEXT, CREATED_BY
) VALUES (
    'user_name', 'ユーザー名', 'text', 30, 'ユーザー名を入力', 'N', 100, 'ユーザー名で検索（部分一致）', 'SYSTEM'
);

INSERT INTO nam_task.M_REPORT_SEARCH_FIELD (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER, PLACEHOLDER, REQUIRED, HELP_TEXT, CREATED_BY
) VALUES (
    'date_from', '対象日From', 'date', 40, 'YYYY-MM-DD', 'N', '検索対象の開始日', 'SYSTEM'
);

INSERT INTO nam_task.M_REPORT_SEARCH_FIELD (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER, PLACEHOLDER, REQUIRED, HELP_TEXT, CREATED_BY
) VALUES (
    'date_to', '対象日To', 'date', 50, 'YYYY-MM-DD', 'N', '検索対象の終了日', 'SYSTEM'
);

COMMIT;

-- ============================================================================
-- 5. 権限確認 (必要な場合のみ DBA が実行)
--    アプリは NAM_TASK で接続し、以下を参照する:
--      nam_user_admin.e_imdb2_users への SELECT 権限 (genWF と同一接続のため通常は付与済)
--    M_REPORT の SEARCH_SQL / DETAIL_SQL / DYNAMIC_SQL で参照する各レポート対象表にも
--    NAM_TASK からの SELECT 権限が必要。
-- GRANT SELECT ON nam_user_admin.e_imdb2_users TO nam_task;
-- ============================================================================

-- ============================================================================
-- 6. 作成結果確認
-- ============================================================================
SELECT table_name FROM all_tables
 WHERE owner = 'NAM_TASK' AND table_name IN ('M_REPORT', 'M_REPORT_SEARCH_FIELD', 'M_ADMIN_USER')
 ORDER BY table_name;

SELECT table_name, constraint_name, constraint_type FROM all_constraints
 WHERE owner = 'NAM_TASK' AND table_name IN ('M_REPORT', 'M_REPORT_SEARCH_FIELD', 'M_ADMIN_USER')
 ORDER BY table_name, constraint_name;
