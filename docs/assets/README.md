# Regenerating these assets

Every image here is a **real output of the skill**, not a mockup — screenshots as code.

| Asset | What it is | How it was produced |
|---|---|---|
| `demo-web.gif` | Live recording of the palette-gen demo project | `scripts/record_web.py --steps steps.json --gif` |
| `screenshot-web.png` | Poster frame of the same demo | `scripts/convert_media.sh poster demo.mp4 screenshot-web.png` |
| `cards-web-gallery.png` | 5 Xiaohongshu cards (live mode, magazine theme) | `scripts/render_cards.py` on palette-gen |
| `cards-walkthrough-gallery.png` | 7 cards (walkthrough mode, blueprint theme) | `scripts/render_cards.py` on right-model-right-job |
| `demo-cli-terminal.png` | Terminal replay frame (CLI fallback) | `scripts/record_terminal.py --cast cast.json` |

To regenerate, run the skill on the corresponding demo project — the pipeline produces these files under `promo/YYYY-MM-DD/`.
