#!/usr/bin/env python3
"""指定した日に、Claude Code の各セッションで実際にやり取りしていた時間を測る。

使い方:
    python3 session_time.py YYYY-MM-DD [--gap 10]

読むもの:
    ~/.claude/projects/*/*.jsonl（セッションの記録）の、時刻・作業フォルダ・セッション名だけ。
    やり取りの本文は読まない。

測り方:
    その日（Mac の現地時刻）の user / assistant の記録の時刻を並べ、
    となり合う時刻の間が --gap 分以下ならその間を「作業中」として足す。
    それより長い間は休みとみなして数えない。

出力（タブ区切り、時間の長い順）:
    分  セッション名  作業フォルダ
"""
import argparse
import collections
import datetime as dt
import glob
import json
import os
import sys


def parse_ts(s):
    # 例: 2026-12-12T00:08:02.094Z → 現地時刻
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("date", help="YYYY-MM-DD（現地時刻の日付）")
    ap.add_argument("--gap", type=float, default=10, help="休みとみなす間（分）")
    args = ap.parse_args()
    day = dt.date.fromisoformat(args.date)
    gap = dt.timedelta(minutes=args.gap)

    rows = []
    pattern = os.path.expanduser("~/.claude/projects/*/*.jsonl")
    for path in glob.glob(pattern):
        times, cwds, title = [], collections.Counter(), None
        try:
            with open(path, encoding="utf-8") as f:
                for line in f:
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    t = r.get("type")
                    if t == "custom-title" and r.get("customTitle"):
                        title = r["customTitle"]
                    elif t == "agent-name" and r.get("agentName") and not title:
                        title = r["agentName"]
                    if t not in ("user", "assistant") or not r.get("timestamp"):
                        continue
                    if r.get("isSidechain"):
                        continue
                    ts = parse_ts(r["timestamp"])
                    if ts.date() != day:
                        continue
                    times.append(ts)
                    if r.get("cwd"):
                        cwds[r["cwd"]] += 1
        except OSError:
            continue
        if not times:
            continue
        times.sort()
        active = dt.timedelta()
        for a, b in zip(times, times[1:]):
            if b - a <= gap:
                active += b - a
        cwd = cwds.most_common(1)[0][0] if cwds else ""
        home = os.path.expanduser("~")
        if cwd.startswith(home):
            cwd = "~" + cwd[len(home):]
        rows.append((active, title or os.path.basename(path)[:8], cwd))

    rows.sort(key=lambda x: x[0], reverse=True)
    for active, title, cwd in rows:
        print(f"{round(active.total_seconds() / 60)}\t{title}\t{cwd}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
