#!/usr/bin/env python3
"""CIO Monthly の PDF から、ページごとのテキストを取り出す。

poppler の pdftotext / pdfinfo / pdftoppm を使う。
（入っていなければ `brew install poppler`）

使い方:
    python3 extract_text.py <資料.pdf> <出力dir>
    python3 extract_text.py <資料.pdf> <出力dir> --render 1,3,5     # 指定ページを画像に
    python3 extract_text.py <資料.pdf> <出力dir> --render all --dpi 110

出力:
    <出力dir>/p01.txt, p02.txt, ...   ページごとのテキスト
    <出力dir>/all.txt                 全文（===== p.N ===== の区切り付き）
    <出力dir>/img/p01.png, ...        --render を指定したページの画像
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import unicodedata

# 原資料のフォルダ。読むだけで、ここには何も書かない。
PROTECTED_ROOTS = ("/Users/hideo/disk01/02_Assets(資産)",)


def _canon(path: str) -> str:
    return unicodedata.normalize("NFC", os.path.realpath(os.path.expanduser(path)))


def refuse_protected(outdir: str) -> None:
    """出力先が原資料のフォルダの中なら止める。"""
    target = _canon(outdir)
    for root in PROTECTED_ROOTS:
        root_c = _canon(root)
        if target == root_c or target.startswith(root_c + os.sep):
            raise SystemExit(
                f"出力先が原資料のフォルダの中です（読むだけの場所）: {outdir}\n"
                "一時フォルダ（scratchpad）など、原資料の外を指定してください。"
            )


def need(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        raise SystemExit(
            f"{tool} が見つかりません。`brew install poppler` で入れてください。"
        )
    return path


def page_count(pdf: str) -> int:
    out = subprocess.run(
        [need("pdfinfo"), pdf], capture_output=True, text=True, check=True
    ).stdout
    m = re.search(r"^Pages:\s+(\d+)", out, re.M)
    if not m:
        raise SystemExit("ページ数が読めませんでした。")
    return int(m.group(1))


def parse_pages(spec: str, total: int):
    if not spec:
        return []
    if spec.strip().lower() == "all":
        return list(range(1, total + 1))
    pages = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            pages.update(range(int(a), int(b) + 1))
        else:
            pages.add(int(part))
    return [p for p in sorted(pages) if 1 <= p <= total]


def main():
    ap = argparse.ArgumentParser(description="PDF をページごとのテキストにする")
    ap.add_argument("pdf")
    ap.add_argument("outdir")
    ap.add_argument("--render", default="", help="画像にするページ（例 1,3,5-7 / all）")
    ap.add_argument("--dpi", type=int, default=110, help="画像の解像度（既定 110）")
    ap.add_argument(
        "--layout", action="store_true", help="段組みを保って抽出する（既定は使わない）"
    )
    args = ap.parse_args()

    pdf = os.path.abspath(args.pdf)
    if not os.path.isfile(pdf):
        raise SystemExit(f"PDF が見つかりません: {pdf}")

    outdir = os.path.abspath(args.outdir)
    refuse_protected(outdir)
    os.makedirs(outdir, exist_ok=True)

    total = page_count(pdf)
    pdftotext = need("pdftotext")

    chunks = []
    for p in range(1, total + 1):
        dest = os.path.join(outdir, f"p{p:02d}.txt")
        cmd = [pdftotext, "-f", str(p), "-l", str(p)]
        if args.layout:
            cmd.append("-layout")
        cmd += [pdf, dest]
        subprocess.run(cmd, check=True)
        with open(dest, encoding="utf-8", errors="replace") as fh:
            chunks.append(f"===== p.{p} =====\n{fh.read().rstrip()}\n")

    with open(os.path.join(outdir, "all.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(chunks))

    rendered = []
    pages = parse_pages(args.render, total)
    if pages:
        imgdir = os.path.join(outdir, "img")
        os.makedirs(imgdir, exist_ok=True)
        pdftoppm = need("pdftoppm")
        for p in pages:
            prefix = os.path.join(imgdir, f"p{p:02d}")
            subprocess.run(
                [pdftoppm, "-png", "-r", str(args.dpi),
                 "-f", str(p), "-l", str(p), "-singlefile", pdf, prefix],
                check=True,
            )
            rendered.append(prefix + ".png")

    print(f"ページ数: {total}")
    print(f"テキスト: {outdir}/p01.txt 〜 p{total:02d}.txt, {outdir}/all.txt")
    if rendered:
        print("画像: " + ", ".join(rendered))


if __name__ == "__main__":
    main()
