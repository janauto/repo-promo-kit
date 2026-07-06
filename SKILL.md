---
name: repo-promo-kit
description: Turn any open-source repo into a ready-to-post promo pack — Twitter thread + Xiaohongshu post, real demo video/GIF, 3:4 image cards. Use for 推广项目、发推、发小红书、写宣传文案, "promote my repo".
---

# repo-promo-kit

对任意开源项目生成一个可直接手动发布的推广内容包：Twitter thread（英文为主）+ 小红书图文（中文），配真实运行的演示视频、GIF、截图和 3:4 图文卡片。

## 产出物

`<repo>/promo/YYYY-MM-DD/` 目录：

```
promo/2026-07-06/
├── twitter/
│   ├── thread.md              # 编号推文 + 每条字符数 + 配媒体标注
│   ├── alt-single-tweet.md    # 单推短版
│   └── media/                 # demo.mp4 / demo.gif / shot-*.png
├── xiaohongshu/
│   ├── post.md                # 3 个候选标题 + 正文 + 话题标签
│   ├── cards/                 # 01-cover.png … NN-cta.png + _preview.png
│   ├── cards-src/             # 卡片 HTML + theme.css + img/（再生成源码）
│   └── media/                 # demo-vertical.mp4 + poster.png
├── assets/                    # demo.webm、steps.json、cast.json、run-log.md、原始截图
├── publish-checklist.md       # 逐平台手动发布步骤
└── regenerate.md              # 各资产生成命令、demo_mode、美学方向、事实来源
```

## 诚实性红线（不可协商）

1. **所有演示媒体必须来自真实运行**。终端回放（record_terminal.py）只能呈现真实命令输出；打字节奏是模拟的，不得据此暗示速度。
2. **禁止编造** star 数、用户数、性能数字、用户评价。对比内容只用可核验事实（功能有无、步骤数、版本）。
3. seed 数据要真实可信，禁止暗示虚假业务成绩的仪表盘数字。
4. 项目跑不起来时（`demo_mode=walkthrough`）：文案禁用"实测/亲测"类措辞（完整禁用词清单见 `references/run-verification.md`），并在 publish-checklist.md 里告知用户。
5. 视频加速、回放模拟须在 regenerate.md 留痕；加速视频在文案里标注（如 "2x speed"）。

一条被拆穿的假演示毁掉的是账号信誉，不止这一篇笔记。

## 中文写作规范

小红书内容和中文推文必须让母语者读起来自然。最常见的失败是翻译腔。

- **短句优先**。英文式长复合句拆成 2–3 个短句。
- **主题先行**："这一步的意义在于……"，不逐词映射英文语序。
- **自然连接词**：因此、所以、不过、此外、首先…然后…最后；少用破折号和分号推进逻辑。
- **量词**：一款技能、一份文档、一套方案、一张截图、一条命令。不用"一个"打天下。
- **标点**：中文文本用中文标点（，。！？；：""''（）——），不混英文逗号句号。
- **语体一致**：口语（就上、搞定）和书面语（显式要求）不混段。小红书取"轻松但不轻浮的分享体"，推文取"清晰的技术书面语"。

常见翻译腔对照：优雅降级→自动降级/兜底；捕获→截图/截取；配方→脚本/配置；解剖→结构/模板。API、Git、CI/CD、agent、token 这类无自然中文对应的保留英文。

## 工作流

七个阶段按序执行。各阶段开头才读对应的 reference 文件，不要提前加载。

### Phase 0 — 环境检测

运行 `scripts/detect_env.sh`。硬底线是 **playwright + chromium + ffmpeg** 三件套——齐了全流程可行。

- chromium 缺失 → 提示 `python3 -m playwright install chromium`
- vhs 缺失且目标是 CLI 项目 → 给一次 `brew install vhs` 建议；用户不装就走 tier 3 兜底，不停顿
- shot-scraper 缺失 → Playwright 兜底即可，不必安装
- 所有 python 脚本统一用 `python3` 调用（playwright 可能装在非默认 env，脚本内部已处理 import 失败提示）

取 `git remote get-url origin` 得到仓库 URL（CTA 卡和文案需要）；没有 remote 时统一用占位符 `github.com/OWNER/REPO`（所有文案和卡片一致使用这一个，不得混用变体），并在 regenerate.md 标注待替换。

### Phase 1 — 项目理解

读 README + 入口代码 + 清单文件（package.json / pyproject.toml / Cargo.toml…），按 `references/visual-capture.md` 的分类表判型。

产出内部**卖点清单**：

1. 一句话价值主张
2. 3–5 个卖点，每条标注证据来源（文件路径或命令）——Phase 4 的每个事实性表述都要能回查到这里
3. 目标人群（决定文案口吻）
4. 可核验的对比点（没有就不做对比卡）

语言默认：Twitter 英文、小红书中文；用户明示则从之。给用户看 5 行以内的"推广角度"摘要后继续，不等确认。

### Phase 2 — 真实运行与演示设计

读 `references/run-verification.md`，按协议在临时目录运行项目（限时 5 分钟，禁 sudo，失败即降级不调试）。

- 跑通 → `demo_mode=live`，设计 3–5 步演示脚本：**前 3 秒必须出现最打动人的画面**；Web 项目先注入真实感 seed 数据
- 跑不通 → `demo_mode=walkthrough`，锁定禁用词清单，素材改走生成式卡片分支
- 实际执行的命令和输出留档 `assets/run-log.md`

### Phase 3 — 录制

**walkthrough 模式整体跳过本阶段**（不读 video-specs.md，无视频/GIF 产出）；视觉素材全部由 Phase 5 的生成式卡片承担，twitter/media/ 里放卡片 PNG（Twitter 每条推最多 4 张图）。

live 模式读 `references/video-specs.md`。

- **Web**：`scripts/record_web.py --steps steps.json`，默认 1280×720 横版（Twitter）。页面响应式好 → `--vertical` 再录一遍竖版给小红书；不适配 → `scripts/convert_media.sh xhs-mp4` 模糊填充转 3:4。`--gif` 给钩子推用。
- **CLI** 三级：vhs .tape（装了就用）→ asciinema+agg → `scripts/record_terminal.py` + cast.json（保底；output 必须是真实输出，先跑命令存档再回放）。
- **静态截图**：`scripts/capture_web.py`，2–4 屏，讲故事优先。
- 抽封面帧：`convert_media.sh poster`。转码完成后核对脚本打印的时长/体积警告。

### Phase 4 — 双平台文案

读 `references/twitter-playbook.md` 和 `references/xiaohongshu-playbook.md`（后者有用户经验补充区，非空时优先遵循）。

- Twitter：thread 5–7 条（首推不带链接、配 GIF）+ 单推短版；每条标字符数（CJK 按 2 计）
- 小红书：3 个候选标题（≤20 字）+ 正文 500–800 字六段式 + 5–8 个话题标签
- **事实自检**：每个事实性表述回查 Phase 1 卖点清单；walkthrough 模式逐条比对禁用词清单
- 中文过一遍上文写作规范

### Phase 5 — 图文卡片

读 `references/card-design.md`。

1. 选一种美学方向（6 选 1，同仓库连续两次不重复），写本次 `theme.css`（主色从项目 logo/界面取）
2. 从 `templates/cards/` 复制骨架到输出包 `cards-src/`，连同 `templates/card-base.css`；填入 Phase 4 文案 + Phase 3 真实截图（图片复制进 `cards-src/img/`，保持自包含）
3. `python3 scripts/render_cards.py --src cards-src -o cards`
4. 退出码 2（溢出/元素重叠/占位符残留）→ 缩短文案重渲，不缩字号
5. Read `cards/_preview.png` 做视觉 QA：封面缩略仍可读、无拉伸、风格统一、页码连续。**退出码 0 不等于无溢出**——自动检测抓不住所有排版问题，preview 目检不可省

### Phase 6 — 打包交付

1. 按"产出物"结构组装目录
2. 写 `publish-checklist.md`：Twitter（视频上传注意、thread 发布顺序、alt text）、小红书（图片顺序、链接放评论区并抢首评、封面与标题互补）；walkthrough 模式附诚实性声明
3. 写 `regenerate.md`：每个资产的生成命令、demo_mode、美学方向、事实来源清单
4. 给用户交付摘要：产物清单 + 哪些是实录哪些是回放/走读 + 建议将 `promo/` 加入 .gitignore（或只提交 cards-src）

## 出问题时

- 项目跑不起来 → walkthrough 模式照样交付：代码走读卡 + 架构卡 + 受限文案。明说，不装。
- 没有 git remote → 链接用占位符，交付时提醒用户补
- GIF 超 15MB → 降 fps/宽度，再不行砍演示步骤；不牺牲文字清晰度
- 卡片文案反复溢出 → 这是文案太长的信号，回 Phase 4 精简，不是排版问题
- 用户只要单平台 → 跳过另一平台的阶段分支即可，目录结构保留单侧
