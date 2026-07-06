# 项目判型与素材捕获

目标：给每个项目拿到当前环境能支持的最真实的演示素材。真实录屏 > 真实截图 > 生成式视觉。任何分支失败都降级，不阻塞流程。

## Step 1：判型（先匹配先赢，可多型并存）

| 信号 | 类型 |
|---|---|
| `index.html` / 前端框架依赖（react/vue/svelte）/ `dev`+`start` 脚本起端口 / Django-Flask-FastAPI-Express / 文档里有 demo URL | **Web UI** |
| package.json 有 `bin` / pyproject 有 `console_scripts` / Go 的 `cmd/` / clap 风格的 `src/main.rs` / README 里有 `$ tool ...` 用法 | **CLI** |
| 发布到包仓库、被 import 而非执行（`lib/`、带 exports 的 `src/`、无入口） | **Library** |
| 基本是 `.md`、配置文件、agent 定义、dotfiles——没有可执行体 | **Config/文档包** |

## Step 2：尝试运行（Web UI 和 CLI）

在临时目录按序尝试：`docker compose up` → `npm install && npm run dev|start` → `pip install -r requirements.txt && python main.py|app.py` → `make run`。总投入限 5 分钟。缺系统依赖、要 API key、要数据库、构建报错——都是**降级信号**，不是要解决的问题。禁 sudo，不调试目标项目。

有已发布的 live demo URL 就直接用它，不必本地跑。

跑通 → `demo_mode=live`；跑不通 → `demo_mode=walkthrough`（见 run-verification.md 的降级契约）。

## Step 3：捕获

### Web UI

1. 录屏：`scripts/record_web.py` + steps.json（见脚本头部格式说明）。演示脚本 3–5 步，前 3 秒出爆点。
2. 静态截图：`scripts/capture_web.py`（shot-scraper 优先、Playwright 兜底），选 2–4 屏讲故事的画面，1280×800，`--js` 去掉 cookie 横幅/开发工具条。
3. 用真实感 seed 数据填充界面——空状态卖不动任何东西；但数据不得暗示虚假业务成绩（诚实性红线）。

### CLI

1. **vhs**（装了就是首选，.tape 即代码可重跑）：
   ```
   Output demo.gif
   Set FontSize 18
   Set Width 1200
   Type "mytool analyze ./data"
   Enter
   Sleep 3s
   ```
2. **asciinema + agg**：`asciinema rec -c "mytool ..." session.cast` → `agg session.cast demo.gif`。
3. **HTML 终端回放**（保底，零新依赖）：先真实运行命令、把 stdout 存档，再用 `scripts/record_terminal.py` + cast.json 回放录制。output 字段只能填真实输出。

### Library / Config / 文档包（walkthrough 模式）

没有可运行界面时，视觉素材改为**生成式卡片**，走 render_cards.py 管线渲染成图（不是 markdown 里的 Mermaid）：

- 架构/流程卡：把项目的核心流程画成卡片内的简洁流程块（HTML/CSS 实现）
- 代码走读卡：真实代码片段 + 讲解（用 card-base.css 的 `.code` 块）
- 前后对比卡：配置前/配置后的行为差异（只用可核验事实）

## 素材整理

所有原始素材（webm、steps.json、cast.json、原始截图）存输出包 `assets/`，生成命令写进 `regenerate.md`——素材即代码，项目更新后可一键重生成。
