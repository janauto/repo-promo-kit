# 视频规格与 ffmpeg 配方速查

> 平台规则截至 2026-07，发布前自查平台最新要求。

## 双平台规格

| 项 | Twitter | 小红书 |
|---|---|---|
| 画幅 | 16:9 横版（1280×720 起） | 3:4 或 9:16 竖版优先（1080×1440 / 1080×1920） |
| 格式 | MP4，H.264 + AAC，yuv420p | MP4，H.264 |
| 时长上限 | 140 秒（2:20） | 5 分钟 |
| 建议时长 | **15–45 秒** | **30–90 秒** |
| GIF | ≤15MB（推文内自动播放） | 不支持 GIF，用视频 |
| 封面 | 自动取帧，可传自定义 | 首图/封面决定点击率，必传 |

## 制作原则

- **前 3 秒必须出现最打动人的画面**——观众在前 3 秒决定划走还是留下。演示脚本设计时把爆点前置，不要从"打开首页等加载"开始。
- 录制源统一为 webm（Playwright 原生输出），保留在 assets/ 作为再生成源。
- 加速处理（setpts）必须在文案里标注"2x speed"——诚实性红线。

## 配方（scripts/convert_media.sh 已封装）

```bash
convert_media.sh twitter-mp4 in.webm out.mp4        # H.264/yuv420p/30fps/faststart，>140s 警告
convert_media.sh twitter-gif in.webm out.gif        # 两遍调色板，fps=12 宽960，>15MB 警告
convert_media.sh xhs-mp4     in.webm out.mp4        # 横版→1080x1440 竖版，模糊填充上下
convert_media.sh speedup     in.mp4  out.mp4 2      # 2x 加速（文案必须标注）
convert_media.sh poster      in.mp4  poster.png 1   # 抽第 1 秒做封面帧
```

裸命令（脚本不可用时）：

```bash
# webm → Twitter MP4
ffmpeg -i in.webm -c:v libx264 -pix_fmt yuv420p -r 30 -crf 20 \
  -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" -movflags +faststart out.mp4

# 两遍调色板 GIF（体积小、色彩准）
ffmpeg -i in.webm -vf "fps=12,scale=960:-1:flags=lanczos,palettegen" pal.png
ffmpeg -i in.webm -i pal.png -lavfi "fps=12,scale=960:-1:flags=lanczos[x];[x][1:v]paletteuse" out.gif

# 横版 → 3:4 竖版（模糊填充）
ffmpeg -i in.webm -lavfi \
  "[0:v]scale=1080:1440:force_original_aspect_ratio=increase,crop=1080:1440,boxblur=24:6[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart out.mp4
```

## GIF 体积控制

源片段 ≤20 秒。超 15MB 依次尝试：fps 12→10、宽 960→800、裁掉开头结尾的静止段。都不行就砍演示步骤，不要牺牲清晰度到看不清文字。

## 竖版录制优先于竖版转换

页面响应式良好时，直接用 `record_web.py --vertical`（930×1240 视口）重录一遍竖版——原生竖版画面利用率远高于模糊填充。填充转换是页面不适配竖屏时的兜底。
