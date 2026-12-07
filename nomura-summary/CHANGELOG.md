# nomura-summary 変更履歴

## v1.3.0（2026-12-07）

- `scripts/preview.py` を追加。作ったデッキの各スライドを画像に描き起こし、文字が枠に収まらない箇所を赤枠で示す。
  Mac の PowerPoint / Keynote は AppleScript からサンドボックス外のファイルを開けず（-9074 / -609）、
  PDF 変換での目視確認ができないため、その代用。
- `SKILL.md` §7（検証）を、validate.py → preview.py での目視 → 原資料との突き合わせ、の3手順に書き換え。
  横長のグラフを2枚並べると小さくなりすぎる点への注意も追記。
- `SKILL.md` §1 に、Mac で動かすときの道具（poppler、python-pptx・Pillow を入れた `.venv`）を明記。
- 作成済みのデッキに CIO Monthly 2026年12月号（16枚）を追加。

## v1.2.0（2026-10-29）

- Nomura21 Global に対応。SKILL.md に標準構成と図の切り出し方（MEMO欄・注記欄を除く）を追加
- `nomura_deck.py`：表の空セルで行が高くなる不具合を修正
- `extract_figures.py`：`crop()` が出力先フォルダを自動で作るよう修正
- 手本 `examples/build_n21g.py`（Nomura21 Global 2026年11月号、16枚）を追加

## v1.1.0（2026-10-29）

- 国際金融為替ウィークリーに対応。SKILL.md に為替ウィークリーの標準構成を追加
- `nomura_deck.py`：折れ線グラフ `line_chart` を追加（予想値の推移などに使用）
- `extract_figures.py`：左右2枚組の図を見出しの位置で自動的に分けるよう改良。下端を直下の「出所」行で切り、本文の混入を防止。「出所:」形式の資料にも対応
- 手本 `examples/build_fx_weekly.py`（国際金融為替ウィークリー 2026年10月26日号、15枚）を追加

## v1.0.2（2026-10-29）

- 保守手順を実態に合わせて修正：Claude がクラウド側から GitHub に反映し、Mac では `git pull` と版の目印（タグ）付けだけを行う
- 反映が断られた場合の代わりの手順（Mac から反映）と、二重反映をしない注意を追加
- 取扱説明書に、Claude に保存されたスキルを zip でアップロードし直す手順を追加

## v1.0.1（2026-10-29）

- 資材の置き場所を `011_公表情報/_要約スキル資材/` から `~/claude-skills/nomura-summary/`（Git管理）に変更
- SKILL.md の資材パスをフォルダ構成（scripts/・assets/・examples/）に合わせて更新
- SKILL.md・取扱説明書に Git での更新手順を追加

## v1.0.0（2026-10-29）

最初の版。

- `/nomura-summary` と明示したときだけ起動する
- テンプレート `FreeForm_Form16-10(メイリオ).pptx` を使い、編集できるPowerPointを作成（EIZOロゴはテンプレートから削除済み）
- 前号を読み込んで、投資判断・予想値・相場水準の変化をスライドに反映
- 原資料の写真・図表を切り出して配置（出典ページ付き）。`extract_figures.py` を追加
- 作図ヘルパー `nomura_deck.py`：表紙（写真付き）、カード、KPI、フロー、表、CIO VIEW マトリクス、縦・横・積み上げの棒グラフ
- 手本：CIO Monthly 2026年10月号（16枚）、野村週報 2026年10月26日号（11枚）
- 取扱説明書（README.md）を追加
