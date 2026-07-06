# 卡片视觉规范（小红书 3:4 图文卡）

## 硬约束（不可协商）

- 画布 **1242×1656**（3:4）。渲染管线：2x 截屏 → Pillow LANCZOS 降采样。
- 安全边距 **≥80px**（card-base.css 的 `--safe`，默认 96px）。
- 正文最小字号 **40px**（1242px 宽的画布在手机上约等于 12–13pt）。
- 中文字体栈只用系统字体：PingFang SC / Songti SC / STSong / Hiragino Sans GB / SF Mono（代码）。禁用需下载的 webfont——headless 渲染会豆腐块或回退。
- 文字与背景对比度 ≥4.5:1。
- 截图禁止拉伸：`.shot-frame img` 宽度自适应、高度自然；需要裁切用 `.fill` 变体（object-fit: cover）。
- 每张卡右下角页码、左下角仓库名（`.footer`），封面除页码外同。

## 卡片角色与插槽（templates/cards/）

| 骨架 | 角色 | 必填插槽 | 备注 |
|---|---|---|---|
| cover.html | 封面 = 点击率 | 钩子标题（≤2行，每行≤9汉字）、一句话价值主张、主视觉 | 主视觉必须是真实截图/录制帧 |
| pain.html | 痛点共鸣 | 总起句 + 2~3 条场景化痛点 + 转折句 | 痛点必须可追溯到卖点清单 |
| feature.html | 功能亮点 | 功能名 + 1 张真实截图 + 说明 | 一卡一功能，可复制多份；讲代码层面的功能时，`.shot-frame` 可替换为 `.code` 代码块（真实代码片段） |
| compare.html | 对比 | before/after 两块 | 只用可核验事实；没有扎实对比点就删卡 |
| cta.html | 行动号召 | 3 步上手 + 仓库链接 + 互动引导 | 链接写卡上 + "链接在评论区" |

标准组合 5–7 张：cover → pain → feature×1~3 → compare（可选）→ cta。

## theme.css 变量契约

骨架只消费变量，风格全部由每次新写的 theme.css 决定：

```css
:root {
  --bg: ...;            /* 背景基色 */
  --ink: ...;           /* 正文色 */
  --muted: ...;         /* 次要文字 */
  --accent: ...;        /* 强调色（唯一的锐利颜色）*/
  --display-font: ...;  /* 标题字体（系统字体）*/
  --body-font: ...;     /* 正文字体 */
  --radius: ...;        /* 圆角 */
  --safe: ...;          /* 安全边距，≥80px */
  --texture: ...;       /* 背景纹理：渐变/网格，禁纯白 */
}
```

## 反 AI 味机制

每次生成**从 6 种美学方向中择一**，同一仓库连续两次生成不得重复（记录在 regenerate.md）：

| 方向 | 字体对（display + body） | 色彩感觉 | 纹理建议 |
|---|---|---|---|
| 杂志编辑风 | Songti SC + PingFang SC | 米白底 + 一个饱和印刷色 | 纵向微渐变 |
| 终端黑客风 | SF Mono + PingFang SC | 近黑底 + 荧光绿/青 | 扫描线/网点 `repeating-linear-gradient` |
| 手账柔和风 | 圆体感（PingFang SC W600）+ PingFang SC | 低饱和奶油色系 | 圆点网格 |
| 粗野主义 | PingFang SC Heavy + PingFang SC | 高对比原色块 + 黑描边 | 大色块拼接 |
| 工程蓝图风 | SF Mono + PingFang SC | 深蓝底 + 白线框 | 方格网 `linear-gradient` 叠加 |
| 便签拼贴风 | Songti SC + PingFang SC | 纸黄便签块 + 深灰底 | 卡内嵌"便签"色块 + 微旋转 |

通用规则：
- 主色优先从项目 logo / 品牌色 / 界面主色取；强调色必须锐利（不要灰蒙蒙的中间色）。
- 背景必须有纹理或渐变，禁纯白 `#fff` 平铺——纯白是 AI 味的第一标志。
- emoji 克制：每卡 ≤1 处，只在 kicker 或 item 编号处；标题里禁 emoji 堆砌。
- 阴影只用一层（card-base.css 已定），不要叠加发光。

## QA 清单（渲染后必查）

1. `render_cards.py` 退出码为 0（无 OVERFLOW / PLACEHOLDER 警告）。
2. Read `_preview.png` 联览图：
   - 封面缩到 20% 仍能读出钩子标题（squint test）；
   - 无截图拉伸变形；
   - 各卡风格统一（同一 theme.css）；
   - 页码连续。
3. 有溢出 → 缩短文案（不是缩小字号）→ 重渲。字号floor不可破。
