# cio-monthly-digest — CIO Monthly の読み解き要約

野村證券「Nomura CIO Monthly」の最新号を、**読んで分かる文章の要約**にするスキルです。
あわせて **過去号と比べて何が変わったか**（投資判断の変更、予想値の修正、テーマの移り変わり）を押さえます。

- 呼び出し：`/cio-monthly-digest`、または「CIO Monthly を要約して」「CIO Monthly の最新号」
- 出す物：Markdown ファイル 1本（`~/claude-work/資産管理(Main)/CIO_Monthly/成果物/` に保存）＋ チャットでの短い要点
- 原資料のフォルダ（`~/disk01/02_Assets(資産)/`）は**読むだけ**。中にフォルダもファイルも作りません

## 既存スキルとの使い分け

| 欲しいもの | 使うスキル |
|---|---|
| 編集できる PowerPoint のスライド（図表・写真入り） | `/nomura-summary` |
| 読み物としての要約、過去号との違い | **`/cio-monthly-digest`（このスキル）** |
| CIO Monthly 以外の野村の資料（週報・為替ウィークリー・Nomura21 Global など） | `/nomura-summary` |

同じ号について両方を作ってもかまいません。このスキルの要約は `成果物/` に保存します。
PowerPoint を同じ `成果物/` に置くときは、ファイル名を同じ形（`YYYYMMDD_CIO_Monthly(YYYY年MM月号)_要約.pptx`）にし、
拡張子（`.pptx` と `.md`）で区別します。
（`/nomura-summary` 自身の保存先は、v1.3.0 の時点では原資料フォルダ内の `可視化(Claude)/` のままです）

## 使い方

```
/cio-monthly-digest
```
最新号が対象になります。号を指定したいときは続けて書きます。

```
/cio-monthly-digest 2026年10月号
/cio-monthly-digest 最新号を、過去6か月と比べて
```

## 必要な道具

PDF を読むために **poppler** が必要です。

```bash
brew install poppler
```

入っているか確かめるには：

```bash
which pdftotext
```

> Claude の PDF 読み取り機能も内部で poppler の `pdftoppm` を使います。poppler がないと PDF はまったく読めません。

## 資料の置き場所

```
/Users/hideo/disk01/02_Assets(資産)/01_資産運用/01_野村證券_全般/011_公表情報/CIO_Monthly/
├─ 2023/ … 2026/
│   ├─ CIO_Monthly(2026年12月号).pdf          ← 原資料
│   ├─ CIO_Monthly(2025年12月号)/             ← 号がフォルダになっている例もある
│   └─ 解説CIO_Monthly(2026年12月号)/
│       ├─ 可視化(Claude)/                    ← v1.0.0 までの保存先。今は読むだけ
│       ├─ GNL/ NoteBookLM/ 可視化(NotebookLM)/  ← NotebookLM の出力。要約の根拠にしない
└─ 01_HISTORY/                                 ← 整理前のもの。見ない
```

ファイル名の括弧は全角・半角が揺れており（`(2026年01月号）.pdf` と `(2026年04月号).pdf`）、
`CIO_monthly` と小文字始まりの号もあります。そのため最新号の判定は、
ファイル名のパターン一致ではなく **年月の数字を拾って比べる** 作りにしてあります。

原資料のフォルダは**読むだけ**です。フォルダの作成・書き込み・移動・削除は一切しません。
作業用のテキストや画像も一時フォルダ（scratchpad）に置き、`scripts/extract_text.py` は
出力先が原資料のフォルダの中だと止まります。

## 保存先とファイル名

```
~/claude-work/資産管理(Main)/CIO_Monthly/成果物/YYYYMMDD_CIO_Monthly(YYYY年MM月号)_要約.md
```

- `YYYYMMDD` は作成日、括弧の中は対象号（月は2桁）。例：`20261210_CIO_Monthly(2027年01月号)_要約.md`
- `成果物/` がなければ作ります（原資料のフォルダの外です）
- 同じ名前のファイルがあれば、上書きせずに確認します
- 要約の先頭に、元にした原資料のパス（`02_Assets(資産)` からの相対パス）を書きます

## 要約の中身（見出しの順番）

1. この号を3行で
2. 今月の要点 — 表紙の「今月の投資戦略」3点
3. **先月からの変化** — 投資判断の変更／予想値の修正／テーマの移り変わり
4. CIO VIEW 一覧 — 10資産 × 直近4号の表
5. ファンダメンタルズ・バリュエーションマップ
6. 資産ごとの読みどころ — 10資産それぞれ
7. 判断が変わる条件（トリガー）
8. 用語ミニ解説
9. 出典

## このスキルが守っていること

- **数値は原資料に書かれたものだけ**を使います。図から目分量で読んだ値は書きません。
- **原資料以外の情報は加えません。** 最新の市況や他社の見方は足しません。
- 図で表現された判断（CIO VIEW のドット位置、前月からの矢印）は、必ずページ画像を見て確かめます。
- NotebookLM の出力（`GNL/` `NoteBookLM/` `可視化(NotebookLM)/`）は原資料ではないので、根拠にしません。
- 推奨・助言の形では書きません。資料の表現をそのまま伝えます。
- 画像は貼りません（原資料の図は著作物のため）。

## 中身のファイル

| ファイル | 役目 |
|---|---|
| `SKILL.md` | スキル本体（Claude に保存する内容と同じもの） |
| `README.md` | この取扱説明書 |
| `CHANGELOG.md` | 変更履歴 |
| `scripts/find_issues.py` | 号を探して新しい順に並べる |
| `scripts/extract_text.py` | PDF をページごとのテキストにする／指定ページを画像にする |
| `assets/digest_template.md` | 要約 Markdown のひな形 |

### スクリプトを単体で使う

```bash
# 最新4号を新しい順に表示
python3 ~/claude-skills/cio-monthly-digest/scripts/find_issues.py --latest 4

# PDF をページごとのテキストにする
python3 ~/claude-skills/cio-monthly-digest/scripts/extract_text.py <資料.pdf> <出力dir>

# 10ページ目と11ページ目を画像にもする
python3 ~/claude-skills/cio-monthly-digest/scripts/extract_text.py <資料.pdf> <出力dir> --render 10,11
```

## 作成済みの要約

| 号 | 作成日 | 主な変更点（その号の） |
|---|---|---|
| 2026年12月号 | 2026-12-07 | 国内債券↑、ハイイールド社債↓、先進国REIT↓ |

（2026年12月号は v1.0.0 で作ったため、原資料フォルダ内の `可視化(Claude)/` にあります。）

## 保守のしかた

1. `SKILL.md` / `scripts/` / `assets/` を直す
2. この README と `CHANGELOG.md`、リポジトリ直下 `README.md` のスキル一覧の「最終更新」を更新する
3. `[cio-monthly-digest] <変更内容>` の形でコミットする
4. 区切りのよい版にはタグを付ける

```bash
cd ~/claude-skills && git tag -a cio-monthly-digest/vX.Y.Z -m "<変更内容>" && git push --tags
```

5. `SKILL.md` を変えたら、**Claude の画面でスキルの更新を保存**する（自動では連動しません）

## 改訂履歴（この説明書）

- 2026-12-10 保存先を原資料フォルダの外（`CIO_Monthly/成果物/`）に変更、ファイル名に作成日を追加（v1.1.0）
- 2026-12-07 初版
