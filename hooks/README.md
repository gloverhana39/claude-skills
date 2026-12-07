# フック（Claude Code の自動実行）

Claude Code の決まった場面で自動的に走らせる仕組みを、ここで管理します。
スキルとは別物なので、`1スキル＝1フォルダ` のルールの外に置いています。

## 大事な前提

**Claude Code はこのリポジトリのフックを直接は読み込みません。**
実際に読まれるのは `~/.claude/settings.json` と、そこに書かれたスクリプトです。
ここにあるのは正本（オリジナル）で、使うときは `~/.claude/hooks/` にコピーします。

```
~/claude-skills/hooks/   … 正本（Git で履歴を残す）
        ↓ コピー
~/.claude/hooks/         … Claude Code が実際に走らせる場所
```

スクリプトを直しただけでは動きは変わりません。必ずコピーし直してください。

## 一覧

| ファイル | いつ走るか | すること |
|---|---|---|
| [worklog-on-stop.sh](worklog-on-stop.sh) | Stop（Claude が応答を終えたとき） | 条件を満たすと、作業ログ（`daily-work-log` スキル。このリポジトリ外）の作成を Claude に差し戻す |

---

## worklog-on-stop.sh

作業ログを毎回手で頼まなくて済むようにするためのフックです。

### 入れ方

1. スクリプトを Claude Code が読む場所にコピーします。

   ```
   mkdir -p ~/.claude/hooks && cp ~/claude-skills/hooks/worklog-on-stop.sh ~/.claude/hooks/ && chmod +x ~/.claude/hooks/worklog-on-stop.sh
   ```

2. `~/.claude/settings.json` に次を書きます（すでに別の設定がある場合は、`hooks` の中に混ぜます。中身を丸ごと置き換えないこと）。

   ```json
   {
     "hooks": {
       "Stop": [
         {
           "hooks": [
             {
               "type": "command",
               "command": "\"$HOME/.claude/hooks/worklog-on-stop.sh\" 2>/dev/null || true",
               "timeout": 15,
               "statusMessage": "作業ログの作成が必要か確認中..."
             }
           ]
         }
       ]
     }
   }
   ```

3. 設定ファイルは作った直後から読み込まれます。新しいセッションを開き直す必要はありません。

### どう動くか

Claude が応答を終えるたびにスクリプトが走り、条件を満たしたときだけ「停止をやめて作業ログを作れ」と Claude に差し戻します（`decision: "block"`）。
満たさなければ何も出さずに静かに終わるので、ふだんは気づきません。

走らせない条件を4つ入れています。

| | 条件 | ねらい |
|---|---|---|
| 1 | 入力の `stop_hook_active` が true | **無限ループの防止。** このフック自身が起こしたターンでは走らせない |
| 2 | セッションの記録が `FIRST_MIN` 行未満 | ひと言のやり取りで走らせない |
| 3 | `Write` / `Edit` / `NotebookEdit` の形跡がない | 雑談・調べものだけのセッションで走らせない |
| 4 | 同じセッションで一度走った後、記録が `GROW_MIN` 行増えていない | 同じ内容を何度も書かせない |

4つめは「増えたら再度走る」作りなので、早めに走っても取りこぼしになりません。作業ログは同じ日付のファイルに `## 作業N` を足す形なので、続きが追記されます。

### 限界（知っておくこと）

- 拾えるのは「Claude が応答を終えた瞬間」だけで、**セッションを閉じた瞬間は拾えません。** 実際には作業がたまった最初の区切りで1回走ります。
- `SessionEnd` フックはセッションが終わってから走るため、Claude を動かせません。Claude を自動で動かせるのは Stop フックだけです。

### しきい値を変える

スクリプト先頭の2つの値を書き換えて、`~/.claude/hooks/` にコピーし直します。

| 変数 | 既定 | 意味 |
|---|---|---|
| `FIRST_MIN` | 150 | 最初に走らせる最小の記録行数 |
| `GROW_MIN` | 400 | 前回からこれだけ増えたら、続きを追記させる |

### 止め方

```
jq 'del(.hooks.Stop)' ~/.claude/settings.json > /tmp/s.json && mv /tmp/s.json ~/.claude/settings.json
```

`settings.json` のコマンドを `2>/dev/null || true` で包んでいるので、スクリプトを消しても壊れても、エラーにはならず静かに無効になります。

### 作業の状態を覚えている場所

`~/.claude/worklog-state/<セッションID>` に、そのセッションで最後に走ったときの記録行数を書いています。30日より古いものは自動で消します。Git 管理外です。

## 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-12-07 | `worklog-on-stop.sh` を追加（作業ログの自動作成） |
