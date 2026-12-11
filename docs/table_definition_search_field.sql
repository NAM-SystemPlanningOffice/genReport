-- ============================================================================
-- SEARCH_FIELD_DEFINITION: 検索フィールド定義マスタ
-- レポート照会で利用する検索フィールドの定義を一元管理
-- ============================================================================
CREATE TABLE GENREPORT.SEARCH_FIELD_DEFINITION (
    -- 基本情報
    FIELD_ID            VARCHAR2(50)    PRIMARY KEY,        -- フィールド識別子 (例: 'user_shozoku', 'date_from')
    FIELD_LABEL         VARCHAR2(100)   NOT NULL,           -- 画面表示ラベル
    FIELD_TYPE          VARCHAR2(20)    NOT NULL,           -- フィールドタイプ
    FIELD_ORDER         NUMBER(5)       DEFAULT 0,          -- 表示順序（同一レポート内での順序制御）

    -- 入力設定
    PLACEHOLDER         VARCHAR2(100),                      -- プレースホルダー
    REQUIRED            CHAR(1)         DEFAULT '0',        -- 必須フラグ (0:任意, 1:必須)
    DEFAULT_VALUE       VARCHAR2(200),                      -- デフォルト値

    -- 選択肢定義（プルダウン用）
    STATIC_OPTIONS      CLOB,                               -- 固定プルダウンの選択肢 (JSON配列: [{"value":"01","label":"選択肢1"}])
    DYNAMIC_SQL         CLOB,                               -- 動的プルダウン用SQL (SELECT value, label FROM ... 形式)

    -- バリデーション
    VALIDATION_RULE     VARCHAR2(200),                      -- バリデーションルール (正規表現等)
    MIN_LENGTH          NUMBER(5),                          -- 最小文字数
    MAX_LENGTH          NUMBER(5),                          -- 最大文字数
    MIN_VALUE           NUMBER,                             -- 最小値（数値型の場合）
    MAX_VALUE           NUMBER,                             -- 最大値（数値型の場合）

    -- ヘルプ・説明
    HELP_TEXT           VARCHAR2(500),                      -- ヘルプテキスト

    -- 運用情報
    IS_ACTIVE           CHAR(1)         DEFAULT '1',        -- 有効フラグ (0:無効, 1:有効)
    CREATED_BY          VARCHAR2(50),                       -- 作成者
    CREATED_AT          TIMESTAMP       DEFAULT SYSDATE,    -- 作成日時
    UPDATED_BY          VARCHAR2(50),                       -- 更新者
    UPDATED_AT          TIMESTAMP       DEFAULT SYSDATE,    -- 更新日時

    -- 制約
    CONSTRAINT CHK_SF_FIELD_TYPE CHECK (FIELD_TYPE IN ('text', 'date', 'datetime', 'number', 'select', 'dynamic_select', 'textarea', 'checkbox')),
    CONSTRAINT CHK_SF_REQUIRED CHECK (REQUIRED IN ('0', '1')),
    CONSTRAINT CHK_SF_IS_ACTIVE CHECK (IS_ACTIVE IN ('0', '1'))
);

-- コメント
COMMENT ON TABLE GENREPORT.SEARCH_FIELD_DEFINITION IS '検索フィールド定義マスタ - レポート照会で使用する検索項目を一元管理';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.FIELD_ID IS 'フィールド識別子 (例: user_shozoku, date_from)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.FIELD_LABEL IS '画面表示ラベル';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.FIELD_TYPE IS 'フィールドタイプ (text/date/datetime/number/select/dynamic_select/textarea/checkbox)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.FIELD_ORDER IS '表示順序（同一レポート内での順序制御用）';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.PLACEHOLDER IS 'プレースホルダー (入力欄に表示するヒント)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.REQUIRED IS '必須フラグ (0:任意, 1:必須)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.DEFAULT_VALUE IS 'デフォルト値 (画面初期表示時の値)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.STATIC_OPTIONS IS '固定プルダウンの選択肢 (JSON配列: [{"value":"01","label":"選択肢1"}])';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.DYNAMIC_SQL IS '動的プルダウン用SQL (SELECT value, label FROM ... 形式。バインド変数: :user_cd, :shozoku, :shozoku_name, :department_main が利用可能)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.VALIDATION_RULE IS 'バリデーションルール (正規表現等)';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.MIN_LENGTH IS '最小文字数';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.MAX_LENGTH IS '最大文字数';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.MIN_VALUE IS '最小値（数値型の場合）';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.MAX_VALUE IS '最大値（数値型の場合）';
COMMENT ON COLUMN GENREPORT.SEARCH_FIELD_DEFINITION.HELP_TEXT IS 'ヘルプテキスト (フィールド説明)';

-- ============================================================================
-- サンプルデータ
-- ============================================================================

-- 共通フィールド: 所属プルダウン（動的）
INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER,
    PLACEHOLDER, REQUIRED,
    DYNAMIC_SQL,
    HELP_TEXT,
    CREATED_BY
) VALUES (
    'user_shozoku',
    '所属',
    'dynamic_select',
    10,
    '所属を選択してください',
    '0',
    'SELECT DISTINCT shozoku AS value, shozoku_name AS label
FROM nam_user_admin.e_imdb2_users
WHERE user_cd = :user_cd
  AND NOT (shozoku = ''2310000'' AND department_main = 0)
ORDER BY shozoku',
    'ログインユーザーの所属（本務・兼務）から選択',
    'SYSTEM'
);

-- 共通フィールド: ユーザーID（テキスト）
INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER,
    PLACEHOLDER, REQUIRED,
    MAX_LENGTH,
    HELP_TEXT,
    CREATED_BY
) VALUES (
    'user_id',
    'ユーザーID',
    'text',
    20,
    'ユーザーIDを入力',
    '0',
    50,
    'ユーザーIDで検索（部分一致）',
    'SYSTEM'
);

-- 共通フィールド: ユーザー名（テキスト）
INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER,
    PLACEHOLDER, REQUIRED,
    MAX_LENGTH,
    HELP_TEXT,
    CREATED_BY
) VALUES (
    'user_name',
    'ユーザー名',
    'text',
    30,
    'ユーザー名を入力',
    '0',
    100,
    'ユーザー名で検索（部分一致）',
    'SYSTEM'
);

-- 共通フィールド: 日付From
INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER,
    PLACEHOLDER, REQUIRED,
    HELP_TEXT,
    CREATED_BY
) VALUES (
    'date_from',
    '対象日From',
    'date',
    40,
    'YYYY-MM-DD',
    '0',
    '検索対象の開始日',
    'SYSTEM'
);

-- 共通フィールド: 日付To
INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER,
    PLACEHOLDER, REQUIRED,
    HELP_TEXT,
    CREATED_BY
) VALUES (
    'date_to',
    '対象日To',
    'date',
    50,
    'YYYY-MM-DD',
    '0',
    '検索対象の終了日',
    'SYSTEM'
);

-- 共通フィールド: ステータス（固定プルダウン）
INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER,
    PLACEHOLDER, REQUIRED,
    STATIC_OPTIONS,
    HELP_TEXT,
    CREATED_BY
) VALUES (
    'task_status',
    'ステータス',
    'select',
    60,
    'ステータスを選択',
    '0',
    '[
        {"value": "NEW", "label": "新規"},
        {"value": "IN_PROGRESS", "label": "進行中"},
        {"value": "COMPLETED", "label": "完了"},
        {"value": "CANCELLED", "label": "キャンセル"}
    ]',
    'タスクのステータス',
    'SYSTEM'
);

-- 共通フィールド: タスクID（テキスト）
INSERT INTO GENREPORT.SEARCH_FIELD_DEFINITION (
    FIELD_ID, FIELD_LABEL, FIELD_TYPE, FIELD_ORDER,
    PLACEHOLDER, REQUIRED,
    MAX_LENGTH,
    HELP_TEXT,
    CREATED_BY
) VALUES (
    'task_id',
    'タスクID',
    'text',
    70,
    'タスクIDを入力',
    '0',
    20,
    'タスクIDで検索（完全一致）',
    'SYSTEM'
);

COMMIT;
