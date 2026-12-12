# daily-report 変更履歴

## v1.0.1 — 2026-12-12

- 定期タスクの時刻を 7:00 から 6:30 に変更（登録時にユーザーが決めた）。README と `scheduled-task/prompt.md` の記載を合わせた
- 書き方の注意に「地の文に `#TODO` と書かない」を追加。最初の実行で 12/08・12/10 の日報の地の文に `#TODO` が入り、Obsidian がタグとして数えていたため

## v1.0.0 — 2026-12-12

最初の版。

- 作業ログ（`~/SecondBrain/Inbox/YYYY-MM-DD.md`）を読んで、1日分の日報を `~/SecondBrain/日報/YYYY-MM-DD_日報.md` に作る
- 見出し：プロパティ（date / type / work_count / categories / themes / log）、今日のまとめ、テーマ別にやったこと、成果物、決めたこと、分かったこと、残っていること、ふりかえり
- 日付の指定がないときは、今日を除く直近14日で日報が抜けている日をすべて、古い順に作る
- `scripts/session_time.py`：セッション記録の時刻から、その日のセッションごとの作業時間を測る（ふりかえりに使う）
- `scheduled-task/prompt.md`：毎朝 7:00 の定期タスクの指示文の写し
