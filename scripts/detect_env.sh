#!/usr/bin/env bash
# detect_env.sh — report which capture/recording tools are available for repo-promo-kit.
# Output: one line per tool, "yes"/"no", plus a suggested tier per pipeline.

check() { command -v "$1" >/dev/null 2>&1 && echo "yes" || echo "no"; }

PY=$(check python3)
GIT=$(check git)
NODE=$(check node)
DOCKER=$(check docker)
SHOTSCRAPER=$(check shot-scraper)
VHS=$(check vhs)
ASCIINEMA=$(check asciinema)
AGG=$(check agg)
FFMPEG=$(check ffmpeg)

PLAYWRIGHT="no"
CHROMIUM="no"
PILLOW="no"
if [ "$PY" = "yes" ]; then
  python3 -c "import playwright" 2>/dev/null && PLAYWRIGHT="yes"
  python3 -c "import PIL" 2>/dev/null && PILLOW="yes"
  if [ "$PLAYWRIGHT" = "yes" ]; then
    # chromium binary present? (playwright install chromium)
    python3 - <<'EOF' 2>/dev/null && CHROMIUM="yes"
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    import pathlib, sys
    exe = p.chromium.executable_path
    sys.exit(0 if exe and pathlib.Path(exe).exists() else 1)
EOF
  fi
fi

echo "python3:      $PY"
echo "git:          $GIT"
echo "node:         $NODE"
echo "docker:       $DOCKER"
echo "playwright:   $PLAYWRIGHT"
echo "chromium:     $CHROMIUM"
echo "pillow:       $PILLOW"
echo "shot-scraper: $SHOTSCRAPER"
echo "vhs:          $VHS"
echo "asciinema:    $ASCIINEMA"
echo "agg:          $AGG"
echo "ffmpeg:       $FFMPEG"
echo "---"

# Hard baseline: playwright + chromium + ffmpeg covers the entire workflow
# (web video, terminal replay video, screenshots, cards, gif/mp4 conversion).
if [ "$PLAYWRIGHT" = "yes" ] && [ "$CHROMIUM" = "yes" ] && [ "$FFMPEG" = "yes" ]; then
  echo "baseline:     OK (playwright + chromium + ffmpeg) — full pipeline available"
else
  [ "$PLAYWRIGHT" = "no" ] && echo "baseline:     MISSING playwright (pip install playwright)"
  [ "$PLAYWRIGHT" = "yes" ] && [ "$CHROMIUM" = "no" ] && echo "baseline:     MISSING chromium (python3 -m playwright install chromium)"
  [ "$FFMPEG" = "no" ] && echo "baseline:     MISSING ffmpeg (brew install ffmpeg)"
fi

if [ "$SHOTSCRAPER" = "yes" ] || [ "$PLAYWRIGHT" = "yes" ]; then
  echo "web-shots:    available"
else
  echo "web-shots:    unavailable (pip install shot-scraper && shot-scraper install)"
fi

if [ "$VHS" = "yes" ]; then
  echo "cli-record:   tier 1 — vhs .tape (best)"
elif [ "$ASCIINEMA" = "yes" ] && [ "$AGG" = "yes" ]; then
  echo "cli-record:   tier 2 — asciinema+agg"
elif [ "$PLAYWRIGHT" = "yes" ] && [ "$CHROMIUM" = "yes" ]; then
  echo "cli-record:   tier 3 — HTML terminal replay via record_terminal.py (built-in fallback)"
else
  echo "cli-record:   unavailable — static styled code blocks only"
fi

if [ "$PILLOW" = "no" ]; then
  echo "cards:        will render at 2x without downscale (pip install pillow for crisp 1242x1656)"
else
  echo "cards:        OK"
fi
