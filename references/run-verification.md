# 运行验证与降级契约

推广内容的公信力建立在"演示为真"上。这份协议保证每一段视频、每一张截图都能追溯到一次真实运行。

## 运行协议

**Config/文档包和 Library 不走运行协议**：逐项核对 visual-capture.md 分类表里的入口信号均不存在、留档 run-log.md，即直接判 `demo_mode=walkthrough`。不要硬"运行"一个 markdown 包。

Web UI 和 CLI 项目：

1. **干净环境**：临时目录里 clone/复制项目，不带任何本会话之外的状态。按 visual-capture.md 的顺序尝试运行，限时 5 分钟。
2. **失败分类**（借用部署验证的分类法）：
   - *Blocker*：装不上/起不来 → 最多再试 2 种运行方式，仍失败进入降级
   - *Friction*：跑起来了但要猜（端口、默认配置）→ 记录进 regenerate.md，继续
   - *Environmental*：沙箱环境问题（无网络、无 docker）→ 记录，如果本地网络正常可以提示用户后重试一次
3. **循环上限 3 次**。到限即降级，不跟项目的 bug 缠斗——修项目不是本技能的工作。
4. **运行留档**：实际执行的每条命令和关键输出存 `assets/run-log.md`。演示脚本（steps.json/cast.json）里的每个动作都必须在留档里有对应事实。

## demo_mode 两态

### live（跑通了）

- 录屏、截图全部来自真实运行
- 文案可以用："实测""上手体验""跑了一遍""亲测"
- Twitter 可用 "I ran it and..." 句式

### walkthrough（没跑通）

素材降级为代码走读卡 + 架构卡（见 visual-capture.md 的生成式卡片分支），文案措辞受限：

**禁用词清单**（中文）：实测、亲测、上手体验、跑了一遍、用了一周、速度飞快（及一切暗示真实使用的表述）
**禁用句式**（英文）："I ran it" / "in my testing" / "blazing fast in practice"

**替代措辞**：从代码看、设计上支持、README 里说、按文档描述、代码里实现了

并且：
- publish-checklist.md 里明确告知用户："本次内容基于代码走读，未实际运行，原因是 X"
- 封面卡不得使用伪造的界面图；用代码/架构视觉替代

## 通过标准（进入 Phase 3 录制前自查）

- demo_mode 已判定并记录
- live 模式：演示脚本的每一步都在 run-log.md 里有真实依据
- walkthrough 模式：禁用词清单已加载，将在 Phase 4 文案自检时逐条比对
