# AutoClip

## Design System
做任何视觉/UI 决策前，先读 `DESIGN.md`。所有配色、字体、间距、圆角、状态表达、按钮样式都以它为准。
未经明确同意不要偏离。代码审查时，发现不符合 `DESIGN.md` 的实现要标出来。

方向一句话：**克制专业 / Calm Premium（参考 Dia Browser）**——安静、留白多、近乎全单色、只用一个克制的蓝做强调。不要玩具撞色、彩色 chip、紫色渐变、霓虹、死黑。

## Roadmap
产品长期规划见 `ROADMAP.md`（账号 / 埋点 / 商业化分阶段）。当前阶段与现状见 `HANDOFF.md`。

## Kids Studio（儿童动画工具）
- **组合技能**（`.claude/skills/`）：新视频用 `kids-episode`（从故事到汇报的完整流程），成片审看用 `kids-watch`（`python -m kids_studio watch`），`kids-evolve`（角色/运动复盘 + 经验 + 工具侦察）仅在用户明确要求升级时使用。它们合并了用户添加的 cartoon-studio、cartoon-video-routine、khayal-studio、letmewatch、vidiq-packaging-studio 的做法；与本文件冲突时以本文件为准。
- **每次用户要一个新视频，都做一个新故事（不重做旧故事）并交付两个版本**（用户 2026-12 的长期要求）：
  1. **5 分钟完整版**：横屏 1920×1080，格式 `episode`（300 秒，9 段），剧集 `epNNN.json`；
  2. **Shorts 版**：竖屏 1080×1920，≤3 分钟（170 秒），剧集 `epNNNs.json`，`"adapted_from": "epNNN"`。
  两个版本都要各自的 YouTube 资料包（标题、描述、标签、缩略图：完整版 1280×720 横屏，Shorts 1080×1920 竖屏）。完整版的描述自动带章节时间戳。见 `kids_studio/README.md`。
- 每个版本交付视频后必须同时给出：**阿拉伯语标题**、**阿拉伯语描述**（用户 2026-12 起要求加上；工具从剧集自动生成，可用 `youtube.description` 覆盖）、**缩略图**（竖屏 1080×1920）和**优质标签**（Tags）。
  数据写在剧集 JSON 的 `youtube` 字段（title、tags、thumbnail，可选 description、keyword、thumbnail_variants），用 `python -m kids_studio youtube <ep.json> -o <dir>` 生成（`make` 对 Shorts 会自动生成）；逻辑在 `kids_studio/youtube.py`（打分+描述+标签补全）和 `thumbnail.py`（多个缩略图候选自动打分择优 + 手机信息流尺寸对比图 `<id>.thumbnails.jpg`）。标题 ≤100 字符（最好 ≤70）、关键词在前 40 字符内、带一个 emoji、不用夸张/诱导词；标签 15–20 个、总长 ≤500 字符，以阿拉伯语为主，少量英文，**禁止其他频道/品牌名**（误导性元数据）；描述首行含关键词、写给家长（孩子学到什么 + 一个可以问孩子的问题）、3 个话题标签、不要求评论（儿童内容评论关闭）。缩略图：角色大而清楚、表情鲜明且有对比、阿拉伯语大字标题（2–4 个词）加一个对话气泡，文字不遮挡任何脸，脸和文字避开底部 20%（Shorts 信息流里标题会盖在那里），所有角色完整出现。交付时把评分报告（`.youtube.md`）里的问题一并说明。
- 提醒用户在上传时把视频设置为「面向儿童」（Made for Kids）。
- **用户 2026-12-19 的决定（覆盖此前「每集复盘升级」「角色/运动持续复盘」「每集工具侦察」三条长期要求）：停止在现有对话里做视频开发与复盘，只保留生产和纠错**，原话：「أريدك ان توقف تطوير الفيديوهات والمراجعة في المحادثات الموجودة والاكتفاء في تصحيح الأخطاء كونه هذه الإجراءات تؤخر انتاج العمل واصبحت حملا زائدا واستهلاكا كثيرا».具体：
  1. 生产照旧：每次要新视频 → 新故事 + 两个版本 + 各自的 YouTube 资料包（上面的规则不变），交付后给阿拉伯语汇报（标题、描述、标签、缩略图、QA 数字、Made for Kids 提醒）。
  2. **不再做**交付后的复盘循环：不改引擎/导演/检查器做「改进」，不跑 `cast` 角色/运动复盘，不做工具侦察，不写长篇 `LESSONS.md`/`CAST_REVIEW.md`/`TOOL_RADAR.md`，不加额外测试。每周工具侦察的定时任务已停用。
  3. **唯一允许的代码改动**：修复会中断渲染或让 QA/check/review 失败的错误，用最小改动，必要时补一个回归测试；在汇报里一句话说明修了什么。
  4. 若用户将来再要求升级/复盘，再恢复上述循环（历史做法见 `kids_studio/LESSONS.md`、`CAST_REVIEW.md`、`TOOL_RADAR.md` 和技能 `kids-evolve`）。

## 协调 / Coordination
- 本仓库由 **SUPREME-MIND-CORE**（`https://github.com/Marshall916/SUPREME-MIND-CORE`）统筹：项目登记、跨项目决策和用户长期要求的汇总记录在那里（`projects/registry.json`、`memory/user_requirements.md`）。本文件仍是本仓库的唯一权威指令；SUPREME-MIND-CORE 只协调，不覆盖这里的规则。
- This repository is coordinated by SUPREME-MIND-CORE (registry, cross-project decisions, consolidated user requirements). This file remains the sole authority for work inside this repository.
