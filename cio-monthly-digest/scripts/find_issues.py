#!/usr/bin/env python3
"""CIO Monthly の号を探して、新しい順に並べる。

ファイル名の括弧が全角・半角で揺れたり、"CIO_monthly" と小文字で
始まる号があるため、ファイル名のパターン一致には頼らず、
名前の中から「<4桁>年<1-2桁>月号」の数字を拾って年月を決める。

使い方:
    python3 find_issues.py                 # 全号を新しい順に表示
    python3 find_issues.py --latest 4       # 最新4号だけ
    python3 find_issues.py --json           # JSON で出す
    python3 find_issues.py --root <パス>    # 保管先を変える
"""

import argparse
import json
import os
import re
import sys
import unicodedata

DEFAULT_ROOT = (
    "/Users/hideo/disk01/02_Assets(資産)/01_資産運用/01_野村證券_全般"
    "/011_公表情報/CIO_Monthly"
)

# 「2026年12月号」「2026年 1月号」などを拾う
YM_RE = re.compile(r"(\d{4})\s*年\s*(\d{1,2})\s*月号")

# 原資料の名前はこれで始まる（大文字小文字は無視）。
# 「解説CIO_Monthly(...)」のフォルダは NotebookLM の出力などで原資料ではないため、
# この条件で自然に外れる。
NAME_PREFIXES = ("cio_monthly", "cio monthly", "ciomonthly")

# 年フォルダ以外（整理前の置き場所など）は見ない
SKIP_DIRS = {"01_history"}


def _norm(name: str) -> str:
    """全角・半角の揺れを吸収した比較用の文字列にする。"""
    return unicodedata.normalize("NFKC", name).strip().lower()


def _is_source_name(name: str) -> bool:
    return _norm(name).startswith(NAME_PREFIXES)


def _year_month(name: str):
    m = YM_RE.search(unicodedata.normalize("NFKC", name))
    if not m:
        return None
    year, month = int(m.group(1)), int(m.group(2))
    if not (1 <= month <= 12):
        return None
    return year, month


def find_issues(root: str):
    """[{year, month, label, pdf, issue_dir}] を新しい順に返す。"""
    issues = {}

    if not os.path.isdir(root):
        raise SystemExit(f"保管先が見つかりません: {root}")

    for entry in sorted(os.listdir(root)):
        if _norm(entry) in SKIP_DIRS:
            continue
        year_dir = os.path.join(root, entry)
        if not (os.path.isdir(year_dir) and re.fullmatch(r"\d{4}", entry)):
            continue

        for item in sorted(os.listdir(year_dir)):
            path = os.path.join(year_dir, item)

            # 1) 年フォルダに直接置かれた PDF
            if os.path.isfile(path) and item.lower().endswith(".pdf"):
                if not _is_source_name(item):
                    continue
                ym = _year_month(item)
                if ym:
                    issues.setdefault(ym, {"pdf": path, "issue_dir": year_dir})
                continue

            # 2) 号ごとのフォルダに入っている PDF
            if os.path.isdir(path) and _is_source_name(item):
                ym_dir = _year_month(item)
                for sub in sorted(os.listdir(path)):
                    sub_path = os.path.join(path, sub)
                    if not (os.path.isfile(sub_path) and sub.lower().endswith(".pdf")):
                        continue
                    if not _is_source_name(sub):
                        continue
                    ym = _year_month(sub) or ym_dir
                    if ym:
                        issues.setdefault(ym, {"pdf": sub_path, "issue_dir": path})

    out = []
    for (year, month) in sorted(issues, reverse=True):
        info = issues[(year, month)]
        out.append(
            {
                "year": year,
                "month": month,
                "label": f"{year}年{month:02d}月号",
                "pdf": info["pdf"],
                "issue_dir": info["issue_dir"],
            }
        )
    return out


def main():
    ap = argparse.ArgumentParser(description="CIO Monthly の号を新しい順に並べる")
    ap.add_argument("--root", default=DEFAULT_ROOT, help="CIO_Monthly フォルダ")
    ap.add_argument("--latest", type=int, default=0, help="最新から何号ぶん出すか")
    ap.add_argument("--json", action="store_true", help="JSON で出す")
    args = ap.parse_args()

    issues = find_issues(args.root)
    if args.latest > 0:
        issues = issues[: args.latest]

    if not issues:
        print("号が見つかりませんでした。", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(issues, ensure_ascii=False, indent=2))
    else:
        for it in issues:
            size = os.path.getsize(it["pdf"]) / (1024 * 1024)
            print(f'{it["label"]}\t{size:.1f}MB\t{it["pdf"]}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
