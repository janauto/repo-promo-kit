<h1 align="center">repo-promo-kit</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Claude_Code-Skill-8A63D2.svg" alt="Claude Code Skill" />
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT" />
  <img src="https://img.shields.io/badge/runtime_deps-zero-brightgreen.svg" alt="Zero runtime deps" />
  <img src="https://img.shields.io/badge/platforms-Twitter_·_小红书-ff2442.svg" alt="Platforms" />
</p>

<p align="center">
  <strong>简体中文</strong> · <a href="#english"><strong>English</strong></a>
</p>

---

<p align="center">
  <strong>把任意开源项目变成能直接发布的推广物料包</strong><br/>
  Twitter thread、小红书图文、真实演示视频/GIF、3:4 图文卡片——全部来自真实运行，绝不造假。
</p>

<p align="center">
  <a href="#快速开始"><strong>快速开始</strong></a> ·
  <a href="#它产出什么"><strong>产出什么</strong></a> ·
  <a href="#工作原理"><strong>工作原理</strong></a> ·
  <a href="#诚实优先"><strong>诚实性红线</strong></a> ·
  <a href="../../issues"><strong>反馈</strong></a>
</p>

## 它产出什么

把它指向一个仓库。它会跑通项目、录下演示、写好文案、设计好卡片，最后交给你一个文件夹，你手动发布就行。

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/assets/demo-web.gif" alt="Web 项目的真实演示录制" /><br/>
      <sub><b>真实演示 GIF</b> —— 脚本录制的浏览器操作，不是效果图</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/assets/demo-cli-terminal.png" alt="CLI 工具的终端回放" /><br/>
      <sub><b>CLI 终端回放</b> —— 展示真实命令输出（一个录制工具都没装也能用）</sub>
    </td>
  </tr>
</table>

**小红书图文卡片** —— 3:4、1242×1656，每次生成换一套设计风格：

<table>
  <tr>
    <td align="center">
      <img src="docs/assets/cards-web-gallery.png" alt="Web 项目的 5 张卡片，杂志风" /><br/>
      <sub><b>Live 模式</b> —— 真实截图直接嵌进卡片（杂志风）</sub>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/assets/cards-walkthrough-gallery.png" alt="配置包的 7 张卡片，蓝图风" /><br/>
      <sub><b>Walkthrough 模式</b> —— 项目跑不起来？改用代码走读 + 架构卡片，如实标注（蓝图风）</sub>
    </td>
  </tr>
</table>

每次运行输出一个文件夹，可以直接复制粘贴到各平台：

```
promo/YYYY-MM-DD/
├── twitter/            thread.md · alt-single-tweet.md · media/(mp4·gif·png)
├── xiaohongshu/        post.md · cards/(png) · cards-src/(html+theme) · media/
├── assets/             demo.webm · steps.json · run-log.md · 原始截图
├── publish-checklist.md   各平台的发布步骤
└── regenerate.md          重新生成每个素材的确切命令
```

## 工作原理

七个阶段。它按项目类型选对录制工具。只要工具缺失或项目跑不起来，就自动降级，绝不卡住。

```mermaid
flowchart LR
    A[阶段0<br/>检测工具] --> B[阶段1<br/>分析仓库]
    B --> C{能跑起来吗?}
    C -->|能| D[阶段2-3<br/>运行+录制<br/>真实演示]
    C -->|不能| E[阶段2-3<br/>走读模式<br/>代码+架构卡片]
    D --> F[阶段4<br/>写文案<br/>Twitter+小红书]
    E --> F
    F --> G[阶段5<br/>渲染3:4卡片]
    G --> H[阶段6<br/>打包+清单]
```

| 项目类型 | 演示由谁录制 |
|---|---|
| **Web 界面** | Playwright 录制脚本化的浏览器操作 → MP4 + GIF（Twitter 用横版，小红书用竖版 3:4） |
| **CLI 命令行** | 装了 `vhs` 就用 → 否则 `asciinema` → 再否则内置 HTML 终端回放（**零额外依赖**） |
| **库 / 配置 / 文档** | 走读模式：架构 + 代码走读卡片，不伪造界面 |

## 快速开始

### 1. 环境要求

| 依赖 | 是否必需 | 用途 | 检查命令 |
|---|:---:|---|---|
| Claude Code | ✅ | 运行技能 | — |
| Python 3 + Playwright + Chromium | ✅ | 截图、视频、卡片渲染 | `python3 -m playwright install chromium` |
| ffmpeg | ✅ | 视频/GIF 转换 | `ffmpeg -version` |
| Pillow (Python) | ➖ | 卡片高清降采样（缺了就用 2x） | `python3 -c "import PIL"` |
| vhs / shot-scraper | ➖ | 更好的 CLI/网页截取（缺了自动兜底） | — |

阶段0 会检查以上全部，并告诉你到底要装什么。任何一项缺失都不会阻断运行。

### 2. 安装

```bash
git clone https://github.com/janauto/repo-promo-kit ~/.claude/skills/repo-promo-kit
```

就这样。没有构建步骤，没有运行时配置。技能现在已在 Claude Code 里全局可用。

### 3. 使用

在任意 Claude Code 会话里，用大白话说就行：

```
帮我把这个项目推广到小红书和 Twitter
```
```
把 https://github.com/OWNER/REPO 做成 Twitter thread + 小红书图文，配真实演示视频
```

接下来技能会接管，把做好的物料包放进 `<repo>/promo/YYYY-MM-DD/`。

<details>
<summary><strong>验证安装</strong></summary>

这款技能是一个配置包，它的冒烟测试就是 Claude Code 能识别它。clone 之后，开一个 Claude Code 会话，说一句「帮我推广这个项目」。`repo-promo-kit` 技能应该会触发，并从阶段0（环境检测）开始。如果没触发，确认 clone 落在了 `~/.claude/skills/repo-promo-kit/`，并且 `SKILL.md` 就在它的根目录。

</details>

## 诚实优先

目的是做能长久的流量。而读者一旦发现演示是假的，流量当场就死。所以规矩很硬：

- **每一段演示都来自真实运行。** 终端回放只展示真实命令输出；打字节奏是动画，输出是事实。
- **不编造任何数字** —— star 数、用户数、跑分、好评一律不造。对比只用可核验的事实（功能有没有、几步搞定、版本号）。
- **项目跑不起来？** 它切到走读模式，文案把「实测」换成「从代码看」，并在发布清单里如实说明。
- **加速和模拟时序** 都记在 `regenerate.md` 里；加速过的片段会在文案里标注「2x speed」。

## 里面有什么

| 路径 | 作用 |
|---|---|
| `SKILL.md` | 七阶段流程 + 诚实性红线 + 中文写作规范 |
| `scripts/` | `detect_env`、`record_web`、`record_terminal`、`render_cards`、`capture_web`、`convert_media` |
| `templates/` | 卡片 HTML 骨架 + `card-base.css`（硬性排版约束）+ 终端回放播放器 |
| `references/` | 手册：Twitter 结构、小红书公式、视频规格、卡片设计（6 种防 AI 味风格） |

卡片风格在六个方向间轮换（杂志 / 终端 / 手账 / 粗野 / 蓝图 / 拼贴），产出永远不会看起来像同一套 AI 模板。

## 贡献与许可证

欢迎提 issue 和 PR。凡是碰到生成逻辑的改动，只有一条底线：**不能让造假变得更容易。** 任何可能导致伪造演示、或含糊其辞文案的改动，都不会合并。

本项目采用 [MIT 许可证](LICENSE)。

<p align="center"><a href="#repo-promo-kit"><sub>⬆ 回到顶部</sub></a></p>

---

<h2 id="english">English</h2>

<p align="center">
  <strong>Turn any open-source repo into a ready-to-post promo pack</strong><br/>
  Twitter thread + Xiaohongshu post + real demo video/GIF + 3:4 image cards — generated from real execution, never faked.
</p>

<p align="center">
  <a href="#quick-start"><strong>Quick Start</strong></a> ·
  <a href="#what-it-produces"><strong>What it produces</strong></a> ·
  <a href="#how-it-works"><strong>How it works</strong></a> ·
  <a href="#honesty-first"><strong>Honesty rules</strong></a> ·
  <a href="../../issues"><strong>Issues</strong></a>
</p>

### What it produces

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

### How it works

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

### Quick Start

#### 1. Prerequisites

| Dependency | Required? | Purpose | Check |
|---|:---:|---|---|
| Claude Code | ✅ | Runs the skill | — |
| Python 3 + Playwright + Chromium | ✅ | Screenshots, video, card rendering | `python3 -m playwright install chromium` |
| ffmpeg | ✅ | Video/GIF conversion | `ffmpeg -version` |
| Pillow (Python) | ➖ | Crisp card downscaling (falls back to 2x) | `python3 -c "import PIL"` |
| vhs / shot-scraper | ➖ | Nicer CLI/web capture (auto-fallback if absent) | — |

Phase 0 checks all of these and tells you exactly what to install — nothing blocks the run.

#### 2. Install

```bash
git clone https://github.com/janauto/repo-promo-kit ~/.claude/skills/repo-promo-kit
```

That's it — no build step, no runtime config. The skill is now available globally in Claude Code.

#### 3. Use it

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

### Honesty first

The whole point is traffic that lasts, and that dies the moment a reader catches a faked demo. So the rules are hard:

- **Every demo comes from real execution.** Terminal replay only shows real command output; typing rhythm is animated, the output is fact.
- **No fabricated numbers** — stars, users, benchmarks, testimonials. Comparisons use only verifiable facts (feature present/absent, step count, version).
- **Can't run the project?** It switches to walkthrough mode and the copy drops "I tested" / "实测" for "the code shows" / "从代码看" — and says so in the publish checklist.
- **Speed-ups and simulated timing** are logged in `regenerate.md`; a sped-up clip gets a `2x speed` label in the copy.

### What's inside

| Path | Role |
|---|---|
| `SKILL.md` | The 7-phase workflow + honesty rules + Chinese writing standards |
| `scripts/` | `detect_env` · `record_web` · `record_terminal` · `render_cards` · `capture_web` · `convert_media` |
| `templates/` | Card HTML skeletons + `card-base.css` (hard layout constraints) + terminal-replay player |
| `references/` | Playbooks: Twitter structure, 小红书 formula, video specs, card design (6 anti-AI-taste themes) |

The card themes rotate across six directions (magazine / terminal / notebook / brutalism / blueprint / collage) so output never looks like the same AI template twice.

### Contributing

Issues and PRs welcome. One bar for anything that touches generation: **it must not make faking easier.** Changes that risk fabricated demos or weasel-word copy won't land.

### License

[MIT](LICENSE)

---

<p align="center">
  <sub>Built alongside <b>砺 / Forge</b> — an AI-native R&D workspace built on one principle: AI is a witness, not a judge.</sub><br/>
  <a href="#repo-promo-kit"><sub>⬆ Back to top</sub></a>
</p>
