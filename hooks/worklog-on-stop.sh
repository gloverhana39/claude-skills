#!/bin/bash
# Stop フック：セッションの作業ログ（daily-work-log）を自動で作らせる。
#
# 仕組み
#   Claude が応答を終えたときに走り、条件を満たすと「停止をやめて作業ログを作れ」と
#   Claude に差し戻す（decision: block）。条件を満たさなければ何もせず静かに終わる。
#
# 走らせない条件（暴走・雑音の防止）
#   1. stop_hook_active … このフック自身が起こしたターンでは走らない（無限ループ防止）
#   2. 記録が FIRST_MIN 行未満 … ひと言のやり取りでは走らない
#   3. ファイルを書き換えた形跡がない … 雑談・調べものだけのセッションでは走らない
#   4. 同じセッションで一度走った後は、記録が GROW_MIN 行増えるまで走らない
#
# 止めたいとき
#   ~/.claude/settings.json の hooks.Stop を消す（またはこのファイルを消す）。
set -u

STATE_DIR="$HOME/.claude/worklog-state"
FIRST_MIN=150   # 最初に走らせる最小の記録行数
GROW_MIN=400    # 前回から増えた行数がこれ以上になったら、続きを追記させる

input=$(cat)

val() { printf '%s' "$input" | jq -r "$1" 2>/dev/null; }

# 1) フック自身が起こしたターンでは何もしない
[ "$(val '.stop_hook_active // false')" = "true" ] && exit 0

sid=$(val '.session_id // empty')
tr=$(val '.transcript_path // empty')
[ -n "$sid" ] || exit 0
[ -f "$tr" ] || exit 0

lines=$(wc -l < "$tr" | tr -d ' ')
case "$lines" in ''|*[!0-9]*) exit 0 ;; esac

# 2) 短いやり取りでは走らせない
[ "$lines" -ge "$FIRST_MIN" ] || exit 0

# 3) ファイルを触っていないセッションでは走らせない
grep -qE '"name": ?"(Write|Edit|NotebookEdit)"' "$tr" || exit 0

# 4) 同じセッションで繰り返し走らせない（前回から十分増えたときだけ追記させる）
mkdir -p "$STATE_DIR"
find "$STATE_DIR" -type f -mtime +30 -delete 2>/dev/null
marker="$STATE_DIR/$sid"
if [ -f "$marker" ]; then
  prev=$(cat "$marker" 2>/dev/null || echo 0)
  case "$prev" in ''|*[!0-9]*) prev=0 ;; esac
  [ "$((lines - prev))" -ge "$GROW_MIN" ] || exit 0
fi
printf '%s' "$lines" > "$marker"

jq -n '{
  decision: "block",
  systemMessage: "作業ログを自動作成します（Stop フック）。不要なら ~/.claude/settings.json の hooks.Stop を外してください。",
  reason: "このセッションの作業ログを作ってください。手順：(1) daily-work-log スキルを読み込む。(2) 保存先は ~/SecondBrain/Inbox/<今日の日付>.md。セッションに SecondBrain フォルダがつながっていない場合は、作業ディレクトリに書いてから案内するのではなく、直接このパスに書いてよい。(3) 同じ日付のファイルがあれば上書きせず、続き番号の「## 作業N」として追記し、先頭のプロパティ（categories・tags・related）にも重複なく値を足す。(4) このセッションの作業がすでに記録済みなら、まだ書いていない分だけを追記する。足すことが何もなければ、ファイルを変えずに「追記なし」と一言だけ返して終える。(5) 終わったら保存先のパスと追記した見出しを1〜2行で伝える。これはフックからの自動実行なので、ユーザーに質問せず進めること。"
}'
