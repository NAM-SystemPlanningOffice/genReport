1.機能概要
    - システム関係の各種データ参照ツール
    - 参照対象は設定情報をOracleDBに追加することにより柔軟に追加できる設計とします
    - Azure App Service (Linux) 上でPythonでFlaskで構築

2.構成要素
　　A.照会画面
      - 参照対象により検索項目、出力項目等の画面フォーマットが異なる
      - 照会が検索→表示のステップ１で終了する場合と、ステップ１で照会したリストをクリックして更に詳細を表示する（ステップ２）のタイプがある
      - 照会内容をExcel出力する機能を付ける
      - ログインユーザーのID、所属は共通的な検索キーとなる
      - 所属、ユーザーによりメニューへの表示を制限できるようにする（デフォルトはログインユーザー全員に表示）
    B.管理画面
      - 検索に利用する項目、検索SQL、ステップ２の検索キーとする項目、検索SQL、利用制限等を入力管理する
      - この項目はOracleのGENREPORT.REPORT_DEFINITION に管理して下さい。

    C. ユーザー情報
      - Oracle DB (COMDB のnam_user_admin.e_imdb2_users)でユーザーに対する所属の取得が可能
      - 所属には本務と兼務があるが、法務コンプライアンス部（shozoku='2310000'）以外は兼務所属としての照会も可
      - 法務コンプライアンス部兼務は法務コンプライアンス部としての照会は出来ない
      - よって、兼務所属がある場合は、自分が照会所属を選択しなければいけない
      - 接続先ホストは環境により異なる（開発/Staging: com-dbdv、Production: com-db）
      - ユーザー情報取得SQL:
        ```sql
        SELECT user_cd, user_name, shozoku, shozoku_name, department_main
        FROM e_imdb2_users
        WHERE NOT (shozoku='2310000' AND department_main=0)
        AND user_cd=:current_user_id
        ```
        ※department_main: 1=本務, 0=兼務

３．インフラ他
  - ユーザー情報の取得方法は、別プロジェクト（genWF）と同じです
  - Oracle接続先も同じです
  - なので、ドキュメントとしてインフラ、環境整備等は不要です。


This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

