#!/usr/bin/env python3
"""render_cards.py — render self-contained card HTML files to 3:4 PNGs (Xiaohongshu).

Each *.html in --src must be self-contained: card-base.css + theme.css + images
all referenced by relative path inside the same directory. Cards render at
--scale (default 2x) then downscale to exactly --width x --height via Pillow
(LANCZOS) for crisp text. A _preview.png contact sheet is written for visual QA.

Usage:
    python3 render_cards.py --src promo/2026-07-06/xiaohongshu/cards-src \\
                            -o promo/2026-07-06/xiaohongshu/cards
Exit codes: 0 ok; 2 = rendered but at least one card OVERFLOWED (fix copy, re-run).
"""
import argparse
import pathlib
import sys


def downscale(raw: pathlib.Path, final: pathlib.Path, w: int, h: int) -> None:
    try:
        from PIL import Image
        img = Image.open(raw)
        img.resize((w, h), Image.LANCZOS).save(final, optimize=True)
        raw.unlink()
    except ImportError:
        raw.rename(final)  # Pillow absent: keep the 2x capture


def make_preview(paths, out: pathlib.Path) -> None:
    try:
        from PIL import Image
    except ImportError:
        return
    thumb_w, gap = 300, 16
    thumbs = []
    for p in paths:
        img = Image.open(p)
        th = round(img.height * thumb_w / img.width)
        thumbs.append(img.resize((thumb_w, th), Image.LANCZOS))
    sheet_w = sum(t.width for t in thumbs) + gap * (len(thumbs) + 1)
    sheet_h = max(t.height for t in thumbs) + gap * 2
    sheet = Image.new("RGB", (sheet_w, sheet_h), "#e8e8e8")
    x = gap
    for t in thumbs:
        sheet.paste(t, (x, gap))
        x += t.width + gap
    sheet.save(out, optimize=True)
    print(f"preview: {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="dir of self-contained card *.html")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--width", type=int, default=1242)
    ap.add_argument("--height", type=int, default=1656)
    ap.add_argument("--scale", type=int, default=2, help="device_scale_factor for capture")
    ap.add_argument("--wait", type=int, default=400, help="ms to wait after load (fonts/images)")
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright missing: pip install playwright && python3 -m playwright install chromium")

    src, out = pathlib.Path(a.src), pathlib.Path(a.out)
    cards = sorted(p for p in src.glob("*.html"))
    if not cards:
        sys.exit(f"no .html files in {src}")
    out.mkdir(parents=True, exist_ok=True)

    rendered, overflows = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            viewport={"width": a.width, "height": a.height},
            device_scale_factor=a.scale,
        )
        for card in cards:
            page.goto(card.resolve().as_uri())
            page.wait_for_timeout(a.wait)
            sw, sh = page.evaluate(
                "[Math.max(document.body.scrollWidth, document.documentElement.scrollWidth),"
                " Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)]"
            )
            if sw > a.width or sh > a.height:
                overflows.append(f"OVERFLOW {card.name}: content {sw}x{sh} > canvas {a.width}x{a.height} — shorten copy and re-render")
            # flex squeeze detection: direct children of .card must not overlap each other
            collisions = page.evaluate("""() => {
                const kids = [...document.querySelectorAll('.card > *')]
                    .map(el => ({tag: el.tagName + (el.className ? '.' + String(el.className).split(' ')[0] : ''),
                                 r: el.getBoundingClientRect()}))
                    .filter(k => k.r.height > 0);
                const hits = [];
                for (let i = 0; i < kids.length; i++)
                    for (let j = i + 1; j < kids.length; j++) {
                        const a = kids[i].r, b = kids[j].r;
                        const ov = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
                        if (ov > 4) hits.push(`${kids[i].tag} overlaps ${kids[j].tag} by ${Math.round(ov)}px`);
                    }
                return hits;
            }""")
            for c in collisions:
                overflows.append(f"COLLISION {card.name}: {c} — content too tall for flex layout, shorten copy")
            leftover = page.evaluate("document.body.innerText.includes('{{')")
            if leftover:
                overflows.append(f"PLACEHOLDER {card.name}: unfilled {{{{...}}}} slot visible in rendered text")
            raw = out / f"_{card.stem}-raw.png"
            page.screenshot(path=str(raw))
            final = out / f"{card.stem}.png"
            downscale(raw, final, a.width, a.height)
            rendered.append(final)
            print(f"rendered: {final}")
        browser.close()

    make_preview(rendered, out / "_preview.png")
    for w in overflows:
        print(w, file=sys.stderr)
    sys.exit(2 if overflows else 0)


if __name__ == "__main__":
    main()
