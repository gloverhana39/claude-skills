# claude-skills

Claude 用のスキルをまとめて管理するリポジトリです。
プログラミングのプロジェクト（`~/projects` 配下の各リポジトリ）とは分けて管理しています。

- 置き場所（Mac）：`~/claude-skills`
- 公開範囲：Private

## スキル一覧

| スキル | 呼び出し | 用途 | 状態 | 最終更新 |
|---|---|---|---|---|
| [nomura-summary](nomura-summary/) | `/nomura-summary <資料>` | 野村證券の投資・為替・金融経済資料（PDF）を要約し、テンプレートを使った編集できるPowerPointにまとめる | 運用中 | 2026-12-12 |
| [cio-monthly-digest](cio-monthly-digest/) | `/cio-monthly-digest` | 野村證券「CIO Monthly」の最新号を文章で要約し、過去号と比べて投資判断・予想値・テーマの変化を押さえる | 運用中 | 2026-12-12 |
| [daily-work-log](daily-work-log/) | `/daily-work-log`、「記録して」「日報」 | Claude で行った作業を1日1ファイルの作業ログ（Markdown）にまとめ、Obsidian の保管庫 `~/SecondBrain/Inbox/` に保存する | 運用中 | 2026-12-08 |
| [daily-report](daily-report/) | 「日報を作って」、毎朝の定期タスク | 作業ログを読んで1日分のまとめの日報を `~/SecondBrain/日報/` に作る。抜けている日は直近14日分まで埋める | 試験中 | 2026-12-12 |

## フック一覧

Claude Code の決まった場面で自動的に走らせる仕組みです。スキルとは別物で、[hooks/](hooks/) にまとめています。

| フック | いつ走るか | 用途 | 状態 | 最終更新 |
|---|---|---|---|---|
| [worklog-on-stop.sh](hooks/worklog-on-stop.sh) | Stop（応答の終わり） | 作業がたまった区切りで、作業ログ（[daily-work-log](daily-work-log/)）の作成を自動で走らせる | 運用中 | 2026-12-08 |

**Claude Code はこのリポジトリのフックを直接は読み込みません。** `~/.claude/hooks/` にコピーし、`~/.claude/settings.json` に登録して使います。入れ方・止め方は [hooks/README.md](hooks/README.md) にあります。

## 管理ルール

### フォルダ構成（どのスキルも同じ形にする）

```
<スキル名>/
├─ SKILL.md        … スキル本体（Claude Code が読み込むもの）
├─ README.md       … 取扱説明書（人が読むもの）
├─ CHANGELOG.md    … このスキルだけの変更履歴
├─ scripts/        … スキルが使うプログラム
├─ assets/         … テンプレートなどの素材
└─ examples/       … 手本・作成例
```

- 1スキル＝1フォルダ。フォルダ名はスキル名（小文字・ハイフン区切り）と同じにします。
- スキル同士でファイルを混ぜません。共通の部品が必要になったら、相談のうえ `_shared/` を作ります。
- `hooks/` はスキルではないので、この形の外に置きます。

### 記録（コミット）のルール

- メッセージの先頭にスキル名を付けます。例：`[nomura-summary] 週報の手本を追加`
- リポジトリ全体の変更は `[repo]` を付けます。例：`[repo] README のスキル一覧を更新`
- フックの変更は `[hooks]` を付けます。例：`[hooks] 作業ログフックのしきい値を変更`
- 変更したら、そのスキルの `CHANGELOG.md` と、上のスキル一覧の「最終更新」も更新します。

### 版の目印（タグ）

- 区切りのよい版には、スキル名付きのタグを付けます。例：`nomura-summary/v1.0.0`
- 戻したいときは、そのタグの状態からファイルを取り出せます。

### 登録しないもの

- 原資料（PDF など）、スキルで作った成果物（要約デッキ・要約 Markdown など）、原資料から切り出した画像
  → 著作物・個人の資料のため。`.gitignore` で除外しています。

## スキルの入れ方（Claude Code で使う）

スキルは **Claude Code だけで使います**（2026-12-12 から。Claude の設定にアップロードした版は消しました）。
`~/.claude/skills/<スキル名>` を、このリポジトリの `~/claude-skills/<スキル名>` へのシンボリックリンクにして読み込みます。

- いまリンクしているもの：`cio-monthly-digest`・`nomura-summary`・`daily-work-log`・`daily-report` の4つ
- **マージすれば、Claude Code ではすぐに新しい版が使われます。** zip を作って上げ直す必要はありません。
- **`~/claude-skills` の作業コピーは、いつも `main` にしておきます。** ブランチでの作業は、一時的な git worktree で行います。
  リンク先は作業コピーそのものなので、作業コピーで別のブランチに切り替えると、作りかけの版がすべてのセッションで動いてしまうためです。

```
# ブランチでの作業（作業コピーは main のまま）
cd ~/claude-skills
git worktree add ../claude-skills-wt -b fix/<内容> main
# … ../claude-skills-wt で編集・コミット・push し、PR を作る …
git worktree remove ../claude-skills-wt   # マージしたら片付ける
```

### 新しいスキルを足したとき

リポジトリの `main` にスキルのフォルダが入ったら、リンクを1つ張ります。

```
ln -s ~/claude-skills/<スキル名> ~/.claude/skills/<スキル名>
ls -l ~/.claude/skills/   # リンク先が ~/claude-skills/<スキル名> になっているか確かめる
```

### チャットやスマホでも使いたくなったら

スキルのフォルダを zip にして、Claude の「カスタマイズ → Skills」にアップロードすれば使えます。
ただし、アップロードした版はこのリポジトリと自動では連動しないので、変えるたびに上げ直しが要ります。

## Mac での基本操作

```
cd ~/claude-skills
git pull          # 最新を取り込む
git log --oneline # 変更の履歴を見る
```
