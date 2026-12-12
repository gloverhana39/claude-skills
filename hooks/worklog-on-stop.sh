#!/bin/bash
# Stop フック：セッションの作業ログ（daily-work-log）を自動で作らせる。
#
# 仕組み
#   Claude が応答を終えたときに走り、条件を満たすと「停止をやめて作業ログを作れ」と
#   Claude に差し戻す（decision: block）。条件を満たさなければ何もせず静かに終わる。
#
# 走らせない条件（暴走・雑音の防止）
#   0. 最初の依頼文に目印 SKIP_MARK があるセッションでは走らない（定期タスクなど）
#      判定できなかったとき（記録が壊れている、jq が無いなど）は、目印なしとみなして
#      今までどおり動く。誤って止まるより、余計に走るほうを選ぶ。
#   1. stop_hook_active … このフック自身が起こしたターンでは走らない（無限ループ防止）
#   2. 記録が FIRST_MIN 行未満 … ひと言のやり取りでは走らない
#   3. 道具を使った回数が TOOLS_MIN 未満 … 雑談・相談だけのセッションでは走らない
#   4. 同じセッションで一度走った後は、記録が GROW_MIN 行増えるまで走らない
#
# しきい値の考え方
#   セッションの終わりを捉えるフックは存在しないので、取りこぼし（最後の作業が
#   記録されないまま閉じること）は 4 のしきい値を下げるしか防ぐ手がない。
#   下げると1セッションに何度も走るが、スキル側が「まだ書いていない分だけ追記、
#   足すことがなければ追記なしで終える」と指示されているため、重複はしない。
#
# 止めたいとき
#   ~/.claude/settings.json の hooks.Stop を消す（またはこのファイルを消す）。
set -u

STATE_DIR="$HOME/.claude/worklog-state"
FIRST_MIN=80    # 最初に走らせる最小の記録行数
GROW_MIN=120    # 前回から増えた行数がこれ以上になったら、続きを追記させる
TOOLS_MIN=8     # 道具を使った応答の回数の下限（これ未満は雑談とみなす）
SKIP_MARK='<!-- worklog:skip -->'  # 最初の依頼文にこれがあれば走らない

input=$(cat)

val() { printf '%s' "$input" | jq -r "$1" 2>/dev/null; }

# 1) フック自身が起こしたターンでは何もしない
[ "$(val '.stop_hook_active // false')" = "true" ] && exit 0

sid=$(val '.session_id // empty')
tr=$(val '.transcript_path // empty')
[ -n "$sid" ] || exit 0
[ -f "$tr" ] || exit 0

# 0) 目印のあるセッション（定期タスクなど）では何もしない
#    見るのは記録の最初の "type":"user" の行（＝最初の依頼文）だけ。ふつうのセッションで
#    目印の話をしても止まらないようにするため。依頼文の前にシステムの注記が付くことが
#    あるので、行頭ではなく本文のどこかに目印があれば止める。
#    jq -c で1件＝1行の JSON 文字列にして先頭の1件だけ取り、もう一度 jq で中身に戻す。
#    壊れた行は fromjson? で読み飛ばす。どこかで失敗すれば first_text は空になり、止めない。
first_text=$(jq -R -c 'fromjson? | select(type == "object" and .type == "user")
  | .message.content
  | if type == "string" then . else ([.[]? | .text? // empty] | join("\n")) end' \
  "$tr" 2>/dev/null | head -n 1 | jq -r '.' 2>/dev/null)
case "$first_text" in *"$SKIP_MARK"*) exit 0 ;; esac

lines=$(wc -l < "$tr" | tr -d ' ')
case "$lines" in ''|*[!0-9]*) exit 0 ;; esac

# 2) 短いやり取りでは走らせない
[ "$lines" -ge "$FIRST_MIN" ] || exit 0

# 3) 道具をほとんど使っていないセッション（雑談・相談）では走らせない
#    Write/Edit の有無では判定できない。記録には道具の定義文も載るので常に一致してしまい、
#    逆に sed やヒアドキュメントで書き換えた場合は Write/Edit が現れない。
#    「道具を使った応答の行数」を数えるのが、書き換え方に左右されない目安になる。
tools=$(grep '"type":"assistant"' "$tr" | grep -c '"type":"tool_use"')
case "$tools" in ''|*[!0-9]*) tools=0 ;; esac
[ "$tools" -ge "$TOOLS_MIN" ] || exit 0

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
