<h1 align="center">repo-promo-kit</h1>

<p align="center">
  <strong>Turn any open-source repo into a ready-to-post promo pack</strong><br/>
  Twitter thread + Xiaohongshu post + real demo video/GIF + 3:4 image cards — generated from real execution, never faked.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Claude_Code-Skill-8A63D2.svg" alt="Claude Code Skill" />
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT" />
  <img src="https://img.shields.io/badge/runtime_deps-zero-brightgreen.svg" alt="Zero runtime deps" />
  <img src="https://img.shields.io/badge/platforms-Twitter_·_小红书-ff2442.svg" alt="Platforms" />
</p>

<p align="center">
  <a href="#quick-start"><strong>Quick Start</strong></a> ·
  <a href="#what-it-produces"><strong>What it produces</strong></a> ·
  <a href="#how-it-works"><strong>How it works</strong></a> ·
  <a href="#honesty-first"><strong>Honesty rules</strong></a> ·
  <a href="../../issues"><strong>Issues</strong></a>
</p>

---

## What it produces

Point it at a repo. It runs the project, records the demo, writes the copy, and designs the cards — then hands you a folder you post by hand.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/assets/demo-web.gif" alt="Live demo recording of a web project" /><br/>
      <sub><b>Real demo GIF</b> — scripted browser recording, not a mockup</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/assets/demo-cli-terminal.png" alt="Terminal replay of a CLI tool" /><br/>
      <sub><b>CLI terminal replay</b> — shows real command output (works with zero recording tools installed)</sub>
    </td>
  </tr>
</table>

**Xiaohongshu (小红书) image cards** — 3:4, 1242×1656, a fresh design theme each run:

<table>
  <tr>
    <td align="center">
      <img src="docs/assets/cards-web-gallery.png" alt="5 cards, magazine theme, for a web project" /><br/>
      <sub><b>Live mode</b> — real screenshots baked into the cards (magazine theme)</sub>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/assets/cards-walkthrough-gallery.png" alt="7 cards, blueprint theme, for a config package" /><br/>
      <sub><b>Walkthrough mode</b> — project can't run? Code-walkthrough + architecture cards instead, honestly labeled (blueprint theme)</sub>
    </td>
  </tr>
</table>

Every run outputs one folder, ready to copy-paste into each platform:

```
promo/YYYY-MM-DD/
├── twitter/            thread.md · alt-single-tweet.md · media/(mp4·gif·png)
├── xiaohongshu/        post.md · cards/(png) · cards-src/(html+theme) · media/
├── assets/             demo.webm · steps.json · run-log.md · raw screenshots
├── publish-checklist.md   per-platform posting steps
└── regenerate.md          exact commands to rebuild every asset
```

## How it works

Seven phases. It picks the right recording tool for the project type, and **degrades instead of blocking** whenever a tool is missing or the project won't run.

```mermaid
flowchart LR
    A[Phase 0<br/>Detect tools] --> B[Phase 1<br/>Analyze repo]
    B --> C{Can it run?}
    C -->|yes| D[Phase 2-3<br/>Run + record<br/>real demo]
    C -->|no| E[Phase 2-3<br/>walkthrough mode<br/>code + diagram cards]
    D --> F[Phase 4<br/>Write copy<br/>Twitter + 小红书]
    E --> F
    F --> G[Phase 5<br/>Render 3:4 cards]
    G --> H[Phase 6<br/>Package + checklist]
```

| Project type | Demo captured by |
|---|---|
| **Web UI** | Playwright records a scripted browser session → MP4 + GIF (horizontal for Twitter, vertical 3:4 for Xiaohongshu) |
| **CLI** | `vhs` if installed → else `asciinema` → else built-in HTML terminal replay (**zero extra deps**) |
| **Library / config / docs** | Walkthrough mode: architecture + code-walkthrough cards, no faked UI |

## Quick Start

### 1. Prerequisites

| Dependency | Required? | Purpose | Check |
|---|:---:|---|---|
| Claude Code | ✅ | Runs the skill | — |
| Python 3 + Playwright + Chromium | ✅ | Screenshots, video, card rendering | `python3 -m playwright install chromium` |
| ffmpeg | ✅ | Video/GIF conversion | `ffmpeg -version` |
| Pillow (Python) | ➖ | Crisp card downscaling (falls back to 2x) | `python3 -c "import PIL"` |
| vhs / shot-scraper | ➖ | Nicer CLI/web capture (auto-fallback if absent) | — |

Phase 0 checks all of these and tells you exactly what to install — nothing blocks the run.

### 2. Install

```bash
git clone https://github.com/janauto/repo-promo-kit ~/.claude/skills/repo-promo-kit
```

That's it — no build step, no runtime config. The skill is now available globally in Claude Code.

### 3. Use it

In any Claude Code session, just ask in plain language:

```
帮我把这个项目推广到小红书和 Twitter
```
```
Turn https://github.com/OWNER/REPO into a Twitter thread + Xiaohongshu post with a real demo video
```

The skill takes over from there and drops the finished pack in `<repo>/promo/YYYY-MM-DD/`.

<details>
<summary><strong>Verify the install</strong></summary>

The skill is a config package — its "smoke test" is that Claude Code picks it up. After cloning, start a Claude Code session and say *"promote my repo"*. The `repo-promo-kit` skill should trigger and begin Phase 0 (environment detection). If it doesn't, confirm the clone landed in `~/.claude/skills/repo-promo-kit/` and that `SKILL.md` sits at its root.

</details>

## Honesty first

The whole point is traffic that lasts, and that dies the moment a reader catches a faked demo. So the rules are hard:

- **Every demo comes from real execution.** Terminal replay only shows real command output; typing rhythm is animated, the output is fact.
- **No fabricated numbers** — stars, users, benchmarks, testimonials. Comparisons use only verifiable facts (feature present/absent, step count, version).
- **Can't run the project?** It switches to walkthrough mode and the copy drops "I tested" / "实测" for "the code shows" / "从代码看" — and says so in the publish checklist.
- **Speed-ups and simulated timing** are logged in `regenerate.md`; a sped-up clip gets a `2x speed` label in the copy.

## What's inside

| Path | Role |
|---|---|
| `SKILL.md` | The 7-phase workflow + honesty rules + Chinese writing standards |
| `scripts/` | `detect_env` · `record_web` · `record_terminal` · `render_cards` · `capture_web` · `convert_media` |
| `templates/` | Card HTML skeletons + `card-base.css` (hard layout constraints) + terminal-replay player |
| `references/` | Playbooks: Twitter structure, 小红书 formula, video specs, card design (6 anti-AI-taste themes) |

The card themes rotate across six directions (magazine / terminal / notebook / brutalism / blueprint / collage) so output never looks like the same AI template twice.

## Contributing

Issues and PRs welcome. One bar for anything that touches generation: **it must not make faking easier.** Changes that risk fabricated demos or weasel-word copy won't land.

## License

[MIT](LICENSE)

---

<p align="center">
  <sub>Built alongside <b>砺 / Forge</b> — an AI-native R&D workspace built on one principle: AI is a witness, not a judge.</sub><br/>
  <a href="#repo-promo-kit"><sub>⬆ Back to top</sub></a>
</p>
