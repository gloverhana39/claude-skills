# cio-monthly-digest 変更履歴

## v1.0.0 — 2026-12-07

初版。

- `SKILL.md`：CIO Monthly の最新号を文章で要約し、過去3号と比べて投資判断・予想値・テーマの変化を押さえる手順を定義
- `scripts/find_issues.py`：号を探して新しい順に並べる。ファイル名の全角・半角括弧の揺れ、`CIO_monthly` の小文字始まり、号がフォルダになっている場合に対応。年月の数字を拾って比較するため、ファイル名のパターンが変わっても最新号を取り違えない
- `scripts/extract_text.py`：poppler（`pdftotext` / `pdfinfo` / `pdftoppm`）を使い、PDF をページごとのテキストにする。`--render` で指定ページを画像にもする
- `assets/digest_template.md`：要約 Markdown のひな形
- `README.md`：取扱説明書
- 2026年12月号で動作を確認
