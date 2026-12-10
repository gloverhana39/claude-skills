# -*- coding: utf-8 -*-
"""作ったデッキの各スライドを画像に描き起こし、はみ出し・重なりを目で確かめる。

python3 preview.py <入力.pptx> <出力dir> [--dpi 130]

LibreOffice や PowerPoint を使わずに動く近似レンダラー。図形の矩形・塗り・文字・
画像・表を、PPTX に書かれた座標そのままで描く。

- 文字が枠に収まらない図形は赤枠で囲み、超過量を標準出力に書き出す
- 本文エリアの目安（x 0.4〜9.6 in、y 0.95〜5.35 in）を緑線で示す
- 書体は Mac の Hiragino Sans GB を使う。メイリオより少し細いため、
  表示は近似と考え、文字量には1割ほど余裕を持たせる

Mac の PowerPoint / Keynote は AppleScript 経由でサンドボックス外のファイルを
開けず（エラー -9074 / -609）、PDF 変換での確認ができないため、これで代用する。
必要なもの：python-pptx、Pillow（`nomura-summary/.venv` に入れてある）
"""
import argparse
import io
import os

# 原資料フォルダ。読むだけで、ここには何も書かない。
ORIGINALS_ROOT = "/Users/hideo/disk01/02_Assets(資産)"


def refuse_originals(path):
    """書き込み先が原資料フォルダの中なら止める。"""
    p = os.path.realpath(os.path.abspath(path))
    root = os.path.realpath(ORIGINALS_ROOT)
    if p == root or p.startswith(root + os.sep):
        raise SystemExit(
            f"書き込み先が原資料フォルダの中です: {p}\n"
            "原資料フォルダは読むだけです。成果物は ~/claude-work/資産管理(Main)/ の下、"
            "作業ファイルは一時フォルダに置いてください。"
        )

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Emu

JP = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FALLBACK = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
_cache = {}


def font(px, bold=False):
    key = (int(px), bold)
    if key not in _cache:
        try:
            _cache[key] = ImageFont.truetype(JP, int(px), index=1 if bold else 0)
        except Exception:
            _cache[key] = ImageFont.truetype(FALLBACK, int(px))
    return _cache[key]


def rgb(c, default=None):
    try:
        if c and c.type is not None and c.rgb is not None:
            return "#%02X%02X%02X" % tuple(c.rgb)
    except Exception:
        pass
    return default


def wrap(draw, text, fnt, maxw):
    """日本語は文字単位、英数は単語単位でおおまかに折り返す。"""
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        t = cur + ch
        if draw.textlength(t, font=fnt) > maxw and cur:
            lines.append(cur)
            cur = ch
        else:
            cur = t
    lines.append(cur)
    return lines


def draw_text_frame(img, draw, tf, x, y, w, h, S, overflow):
    cy = y + 0.04 * S
    maxw = max(w - 0.10 * S, 10)
    for p in tf.paragraphs:
        runs = [r for r in p.runs if r.text]
        if not runs:
            cy += 0.10 * S
            continue
        sz = None
        bold = False
        col = "#262626"
        for r in runs:
            if r.font.size:
                sz = r.font.size.pt
            if r.font.bold:
                bold = True
            c = rgb(r.font.color)
            if c:
                col = c
            if sz:
                break
        sz = sz or 12
        fnt = font(sz / 72 * S, bold)
        text = "".join(r.text for r in runs)
        align = str(p.alignment or "")
        for ln in wrap(draw, text, fnt, maxw):
            tw = draw.textlength(ln, font=fnt)
            tx = x + 0.05 * S
            if "CENTER" in align:
                tx = x + (w - tw) / 2
            elif "RIGHT" in align:
                tx = x + w - tw - 0.05 * S
            draw.text((tx, cy), ln, font=fnt, fill=col)
            cy += sz / 72 * S * 1.28
        cy += 2
    if cy > y + h + 0.06 * S:
        overflow.append((x, y, w, h, cy - (y + h)))


def render(pptx_path, outdir, dpi=130):
    refuse_originals(outdir)
    os.makedirs(outdir, exist_ok=True)
    prs = Presentation(pptx_path)
    SW, SH = prs.slide_width / 914400, prs.slide_height / 914400
    S = dpi
    W, H = int(SW * S), int(SH * S)
    paths = []
    for idx, slide in enumerate(prs.slides, 1):
        img = Image.new("RGB", (W, H), "white")
        draw = ImageDraw.Draw(img)
        overflow = []
        for sh in slide.shapes:
            if sh.left is None:
                continue
            x, y = Emu(sh.left).inches * S, Emu(sh.top).inches * S
            w, h = Emu(sh.width).inches * S, Emu(sh.height).inches * S
            if sh.shape_type == 13:  # PICTURE
                try:
                    im = Image.open(io.BytesIO(sh.image.blob)).convert("RGB")
                    im = im.resize((max(int(w), 1), max(int(h), 1)))
                    img.paste(im, (int(x), int(y)))
                except Exception:
                    draw.rectangle([x, y, x + w, y + h], outline="#999999")
                continue
            if getattr(sh, "has_table", False) and sh.has_table:
                tbl = sh.table
                cw = [Emu(c.width).inches * S for c in tbl.columns]
                rh = [Emu(r.height).inches * S for r in tbl.rows]
                ty = y
                for ri, row in enumerate(tbl.rows):
                    tx = x
                    for ci, cell in enumerate(row.cells):
                        f = rgb(cell.fill.fore_color, "#FFFFFF") if cell.fill.type == 1 else "#FFFFFF"
                        draw.rectangle([tx, ty, tx + cw[ci], ty + rh[ri]], fill=f, outline="#CCCCCC")
                        draw_text_frame(img, draw, cell.text_frame, tx, ty, cw[ci], rh[ri], S, overflow)
                        tx += cw[ci]
                    ty += rh[ri]
                continue
            fill = None
            try:
                if sh.fill.type == 1:
                    fill = rgb(sh.fill.fore_color)
            except Exception:
                pass
            line = None
            try:
                line = rgb(sh.line.color)
            except Exception:
                pass
            if fill or line:
                if str(sh.shape_type).startswith("OVAL") or "OVAL" in str(getattr(sh, "auto_shape_type", "")):
                    draw.ellipse([x, y, x + w, y + h], fill=fill, outline=line)
                else:
                    draw.rectangle([x, y, x + w, y + h], fill=fill, outline=line)
            if sh.has_text_frame and sh.text_frame.text.strip():
                draw_text_frame(img, draw, sh.text_frame, x, y, w, h, S, overflow)
        for (x, y, w, h, over) in overflow:
            draw.rectangle([x, y, x + w, y + h], outline="#FF0000", width=3)
        # 本文エリアの目安線
        draw.rectangle([0.4 * S, 0.95 * S, 9.6 * S, 5.35 * S], outline="#00AA00")
        p = os.path.join(outdir, f"slide{idx:02d}.png")
        img.save(p)
        paths.append(p)
        if overflow:
            print(f"slide{idx:02d}: はみ出しの疑い {len(overflow)} 箇所 "
                  + ", ".join(f"{o[4]/S:.2f}in超過" for o in overflow))
    print(f"{len(paths)} 枚を {outdir} に出力")
    return paths


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("outdir")
    ap.add_argument("--dpi", type=int, default=130)
    a = ap.parse_args()
    render(a.pptx, a.outdir, a.dpi)
