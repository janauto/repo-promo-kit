#!/usr/bin/env python3
"""record_web.py — record a scripted browser demo to webm, then mp4 (+ optional gif).

The demo is driven by a steps.json action list so the recording is reproducible.
Viewport ALWAYS equals record_video_size (mismatched sizes make Playwright
rescale the video and blur it).

steps.json format (list of actions, executed in order):
    [
      {"action": "goto",   "url": "http://localhost:3000"},
      {"action": "wait",   "ms": 800},
      {"action": "click",  "selector": "#new-task"},
      {"action": "type",   "selector": "input.title", "text": "写周报", "delay": 60},
      {"action": "press",  "key": "Enter"},
      {"action": "scroll", "y": 400},
      {"action": "hover",  "selector": ".row:first-child"},
      {"action": "eval",   "js": "document.querySelector('.banner')?.remove()"}
    ]

Usage:
    python3 record_web.py --steps steps.json -o OUTDIR --name demo \\
        [--viewport 1280x720] [--vertical] [--slowmo 120] [--gif] [--max-seconds 60]

--vertical is a 930x1240 (3:4) preset for Xiaohongshu.
Outputs: OUTDIR/{name}.webm (source), {name}.mp4, [{name}.gif]. Prints duration/size.
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys


def run_steps(page, steps, default_wait=400):
    for i, s in enumerate(steps):
        act = s.get("action")
        try:
            if act == "goto":
                page.goto(s["url"], wait_until="networkidle")
            elif act == "wait":
                page.wait_for_timeout(s.get("ms", default_wait))
            elif act == "click":
                page.click(s["selector"])
            elif act == "type":
                page.click(s["selector"])
                page.type(s["selector"], s["text"], delay=s.get("delay", 60))
            elif act == "press":
                page.keyboard.press(s["key"])
            elif act == "scroll":
                page.mouse.wheel(s.get("x", 0), s.get("y", 400))
                page.wait_for_timeout(300)
            elif act == "hover":
                page.hover(s["selector"])
            elif act == "eval":
                page.evaluate(s["js"])
            else:
                print(f"step {i}: unknown action {act!r}, skipped", file=sys.stderr)
        except Exception as e:
            print(f"step {i} ({act}) failed: {e}", file=sys.stderr)
            raise


def ffprobe_duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def to_mp4(webm, mp4):
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(webm),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-crf", "20",
         "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",   # even dimensions for yuv420p
         "-movflags", "+faststart", str(mp4)],
        check=True, capture_output=True)


def to_gif(src, gif, fps=12, width=960):
    palette = gif.with_suffix(".palette.png")
    filters = f"fps={fps},scale={width}:-1:flags=lanczos"
    subprocess.run(["ffmpeg", "-y", "-i", str(src), "-vf",
                    f"{filters},palettegen", str(palette)],
                   check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-i", str(src), "-i", str(palette),
                    "-lavfi", f"{filters}[x];[x][1:v]paletteuse", str(gif)],
                   check=True, capture_output=True)
    palette.unlink(missing_ok=True)


def report(path, limit_mb=None, limit_s=None):
    size_mb = path.stat().st_size / 1e6
    dur = ffprobe_duration(path)
    line = f"{path.name}: {size_mb:.1f}MB"
    if dur:
        line += f", {dur:.1f}s"
    print(line)
    if limit_mb and size_mb > limit_mb:
        print(f"WARNING {path.name} exceeds {limit_mb}MB — shorten the demo or lower fps/width", file=sys.stderr)
    if limit_s and dur and dur > limit_s:
        print(f"WARNING {path.name} exceeds {limit_s}s", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", required=True, help="steps.json path")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--name", default="demo")
    ap.add_argument("--viewport", default="1280x720", help="WxH; must be final video size")
    ap.add_argument("--vertical", action="store_true", help="930x1240 3:4 preset (Xiaohongshu)")
    ap.add_argument("--slowmo", type=int, default=120, help="ms between playwright ops (human pace)")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--max-seconds", type=int, default=60)
    a = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg missing: brew install ffmpeg")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright missing: pip install playwright && python3 -m playwright install chromium")

    w, h = (930, 1240) if a.vertical else map(int, a.viewport.lower().split("x"))
    steps = json.loads(pathlib.Path(a.steps).read_text())
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    tmp = out / "_video_tmp"
    tmp.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(slow_mo=a.slowmo)
        ctx = browser.new_context(
            viewport={"width": w, "height": h},
            record_video_dir=str(tmp),
            record_video_size={"width": w, "height": h},  # MUST equal viewport
            device_scale_factor=1,
        )
        page = ctx.new_page()
        try:
            run_steps(page, steps)
            page.wait_for_timeout(1000)  # settle on final frame
        finally:
            video = page.video
            ctx.close()
            browser.close()
            raw = pathlib.Path(video.path())

    webm = out / f"{a.name}.webm"
    shutil.move(str(raw), webm)
    shutil.rmtree(tmp, ignore_errors=True)

    mp4 = out / f"{a.name}.mp4"
    to_mp4(webm, mp4)
    report(webm)
    report(mp4, limit_s=a.max_seconds)
    if a.gif:
        gif = out / f"{a.name}.gif"
        to_gif(webm, gif)
        report(gif, limit_mb=15)  # Twitter GIF limit
    print(f"done: {out}")


if __name__ == "__main__":
    main()
