#!/usr/bin/env python3
"""record_terminal.py — CLI demo fallback recorder (tier 3, zero extra deps).

Replays REAL command output inside an HTML terminal mock (templates/
terminal-replay.html) and records it with Playwright. Typing rhythm is
simulated; the output text MUST come from actually running the commands
(honesty rule — the skill workflow enforces this upstream).

cast.json format:
    {
      "title": "demo — zsh",            // window title (optional)
      "prompt": "➜ myproject",           // shell prompt shown
      "theme": "dark",                   // dark | light
      "fontSize": 18,
      "events": [
        {"type": "type",   "text": "mytool analyze ./data", "cps": 18},
        {"type": "enter"},
        {"type": "output", "raw": "<real stdout, ANSI ok>", "reveal_ms": 600},
        {"type": "pause",  "ms": 1200},
        {"type": "prompt"}               // start a fresh prompt line
      ]
    }

Usage:
    python3 record_terminal.py --cast cast.json -o OUTDIR --name cli-demo \\
        [--viewport 1280x720] [--gif]
Outputs: OUTDIR/{name}.webm, {name}.mp4, [{name}.gif]
"""
import argparse
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "templates" / "terminal-replay.html"

ANSI_CLASSES = {
    "1": "a-bold", "2": "a-dim",
    "31": "a-red", "32": "a-green", "33": "a-yellow",
    "34": "a-blue", "35": "a-magenta", "36": "a-cyan",
    "91": "a-red", "92": "a-green", "93": "a-yellow",
    "94": "a-blue", "95": "a-magenta", "96": "a-cyan",
}
ANSI_RE = re.compile(r"\x1b\[([0-9;]*)m")


def ansi_to_html(raw: str) -> str:
    """Convert ANSI-colored text to <div>-per-line HTML with span classes."""
    out_lines = []
    for line in raw.replace("\r\n", "\n").split("\n"):
        parts, open_spans, pos = [], 0, 0
        for m in ANSI_RE.finditer(line):
            parts.append(html.escape(line[pos:m.start()]))
            pos = m.end()
            codes = [c for c in m.group(1).split(";") if c]
            if not codes or "0" in codes:
                parts.append("</span>" * open_spans)
                open_spans = 0
            else:
                classes = [ANSI_CLASSES[c] for c in codes if c in ANSI_CLASSES]
                if classes:
                    parts.append(f'<span class="{" ".join(classes)}">')
                    open_spans += 1
        parts.append(html.escape(line[pos:]))
        parts.append("</span>" * open_spans)
        out_lines.append(f"<div>{''.join(parts) or '&nbsp;'}</div>")
    return "".join(out_lines)


def to_mp4(webm, mp4):
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(webm),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-crf", "20",
         "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-movflags", "+faststart", str(mp4)],
        check=True, capture_output=True)


def to_gif(src, gif, fps=12, width=960):
    palette = gif.with_suffix(".palette.png")
    filters = f"fps={fps},scale={width}:-1:flags=lanczos"
    subprocess.run(["ffmpeg", "-y", "-i", str(src), "-vf", f"{filters},palettegen",
                    str(palette)], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-i", str(src), "-i", str(palette),
                    "-lavfi", f"{filters}[x];[x][1:v]paletteuse", str(gif)],
                   check=True, capture_output=True)
    palette.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cast", required=True)
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--name", default="cli-demo")
    ap.add_argument("--viewport", default="1280x720")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--timeout", type=int, default=120, help="max seconds to wait for replay")
    a = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg missing: brew install ffmpeg")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright missing: pip install playwright && python3 -m playwright install chromium")
    if not TEMPLATE.exists():
        sys.exit(f"template missing: {TEMPLATE}")

    cast = json.loads(pathlib.Path(a.cast).read_text())
    for ev in cast.get("events", []):
        if ev.get("type") == "output":
            ev["html"] = ansi_to_html(ev.pop("raw", ""))

    w, h = map(int, a.viewport.lower().split("x"))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        stage = pathlib.Path(td)
        shutil.copy(TEMPLATE, stage / "replay.html")
        (stage / "cast.js").write_text(
            "window.CAST = " + json.dumps(cast, ensure_ascii=False) + ";",
            encoding="utf-8")

        vid_tmp = stage / "video"
        with sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(
                viewport={"width": w, "height": h},
                record_video_dir=str(vid_tmp),
                record_video_size={"width": w, "height": h},
                device_scale_factor=1,
            )
            page = ctx.new_page()
            page.goto((stage / "replay.html").as_uri())
            try:
                page.wait_for_function("window.DONE === true", timeout=a.timeout * 1000)
            except Exception:
                print(f"WARNING: replay did not finish within {a.timeout}s — video truncated", file=sys.stderr)
            video = page.video
            ctx.close()
            browser.close()
            raw = pathlib.Path(video.path())
            webm = out / f"{a.name}.webm"
            shutil.move(str(raw), webm)

    mp4 = out / f"{a.name}.mp4"
    to_mp4(webm, mp4)
    print(f"{webm.name}: {webm.stat().st_size/1e6:.1f}MB")
    print(f"{mp4.name}: {mp4.stat().st_size/1e6:.1f}MB")
    if a.gif:
        gif = out / f"{a.name}.gif"
        to_gif(webm, gif)
        size_mb = gif.stat().st_size / 1e6
        print(f"{gif.name}: {size_mb:.1f}MB")
        if size_mb > 15:
            print(f"WARNING {gif.name} exceeds 15MB Twitter limit", file=sys.stderr)
    print(f"done: {out}")


if __name__ == "__main__":
    main()
