# cio-monthly-digest 変更履歴

## v1.1.0 — 2026-12-10

保存先を原資料フォルダの外に変更。

- `SKILL.md`：保存先を号ごとの `可視化(Claude)/`（原資料フォルダの中）から `~/claude-work/資産管理(Main)/CIO_Monthly/成果物/` に変更。ファイル名を `<作成日YYYYMMDD>_CIO_Monthly(<年>年<月>月号)_要約.md` にし、上書きしないことと、先頭に原資料のパスを書くことを追加。原資料フォルダは読むだけ（作成・書き込み・移動・削除をしない、`cd` しない）と明記
- `scripts/extract_text.py`：出力先が原資料フォルダ（`02_Assets(資産)` 以下）の中なら止まるようにした
- `README.md` / `examples/README.md`：保存先の説明を更新
- 理由：ユーザーの「原資料は読むだけ」のルールと、`~/.claude/settings.json` の編集禁止設定にぶつかり、保存できなくなるため

## v1.0.0 — 2026-12-07

初版。

- `SKILL.md`：CIO Monthly の最新号を文章で要約し、過去3号と比べて投資判断・予想値・テーマの変化を押さえる手順を定義
- `scripts/find_issues.py`：号を探して新しい順に並べる。ファイル名の全角・半角括弧の揺れ、`CIO_monthly` の小文字始まり、号がフォルダになっている場合に対応。年月の数字を拾って比較するため、ファイル名のパターンが変わっても最新号を取り違えない
- `scripts/extract_text.py`：poppler（`pdftotext` / `pdfinfo` / `pdftoppm`）を使い、PDF をページごとのテキストにする。`--render` で指定ページを画像にもする
- `assets/digest_template.md`：要約 Markdown のひな形
- `README.md`：取扱説明書
- 2026年12月号で動作を確認
