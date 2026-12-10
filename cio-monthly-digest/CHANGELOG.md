# cio-monthly-digest 変更履歴

## v1.1.0 — 2026-12-10

保存先を原資料フォルダの外に移した。原資料フォルダ（`~/disk01/02_Assets(資産)/`）は読むだけ、という運用ルールと、
Claude の編集ツールからの書き込み禁止設定に合わせるため。

- `SKILL.md`：
  - 保存先の既定を `~/claude-work/資産管理(Main)/CIO_Monthly/成果物/` に変更（旧：原資料フォルダ内の `解説CIO_Monthly(...)/可視化(Claude)/`、フォルダ作成あり）
  - ファイル名を `YYYYMMDD_CIO_Monthly(YYYY年MM月号)_要約.md` に変更（.pptx も同じ形）。同名があれば上書きせず確認
  - 原資料フォルダの中ではフォルダ作成・書き込み・移動・削除を一切しない、と明記。`可視化(Claude)/` は過去の成果物として読むだけ
  - 要約の先頭に原資料の相対パスを書く
- `scripts/extract_text.py`：出力先が原資料フォルダの中なら止まるようにした
- `assets/digest_template.md`：先頭に「原本」の行を追加
- `README.md`・`examples/README.md`：保存先とファイル名の説明を更新

## v1.0.0 — 2026-12-07

初版。

- `SKILL.md`：CIO Monthly の最新号を文章で要約し、過去3号と比べて投資判断・予想値・テーマの変化を押さえる手順を定義
- `scripts/find_issues.py`：号を探して新しい順に並べる。ファイル名の全角・半角括弧の揺れ、`CIO_monthly` の小文字始まり、号がフォルダになっている場合に対応。年月の数字を拾って比較するため、ファイル名のパターンが変わっても最新号を取り違えない
- `scripts/extract_text.py`：poppler（`pdftotext` / `pdfinfo` / `pdftoppm`）を使い、PDF をページごとのテキストにする。`--render` で指定ページを画像にもする
- `assets/digest_template.md`：要約 Markdown のひな形
- `README.md`：取扱説明書
- 2026年12月号で動作を確認
