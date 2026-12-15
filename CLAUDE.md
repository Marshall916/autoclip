# AutoClip

## Design System
做任何视觉/UI 决策前，先读 `DESIGN.md`。所有配色、字体、间距、圆角、状态表达、按钮样式都以它为准。
未经明确同意不要偏离。代码审查时，发现不符合 `DESIGN.md` 的实现要标出来。

方向一句话：**克制专业 / Calm Premium（参考 Dia Browser）**——安静、留白多、近乎全单色、只用一个克制的蓝做强调。不要玩具撞色、彩色 chip、紫色渐变、霓虹、死黑。

## Roadmap
产品长期规划见 `ROADMAP.md`（账号 / 埋点 / 商业化分阶段）。当前阶段与现状见 `HANDOFF.md`。

## Kids Studio（儿童动画工具）
- 视频默认做成 YouTube Shorts（竖屏 1080×1920，≤3 分钟），见 `kids_studio/README.md`。
- 每次做完一个 Shorts，交付视频后必须同时给出**阿拉伯语**的 YouTube 标题和简介（描述），并存到
  `kids_studio/episodes/<id>.youtube.md`。标题 ≤100 字符、关键词靠前、带一个 emoji；简介包含：故事钩子、孩子学到什么、给家长的一句互动建议、适合年龄、末尾 3–7 个阿拉伯语话题标签和 `#Shorts`。
- 提醒用户在上传时把视频设置为「面向儿童」（Made for Kids）。
