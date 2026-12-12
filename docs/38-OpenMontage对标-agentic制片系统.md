# 38 · OpenMontage 对标：爆火 GitHub 开源 agentic 视频制片系统（skills 体系拆解）

> 核实日期：2026-12-12。数据经 GitHub API 实测（星标 / fork / license / 最近 push / 目录树），不记录二手转载猜测。
> 起因：抖音博主「多米聊ai」一条作品（标题片段「GitHub项目又爆了！一个直接对标好莱坞的导演级…」），要求看视频并把博主提到的 GitHub 项目 / skills 提取核实。

## 一、视频溯源与锁定结论

### 1.1 作品信息（可溯）

- 短链（用户给定）：`https://v.douyin.com/Py0zVOszhRA/`，302 到 `https://www.iesdouyin.com/share/video/7716489189168090419/`，作品页 `https://www.douyin.com/video/7716489189168090419`。
- aweme_id：`7716489189168090419`；残留页面元数据显示 2026-12-12 发布、0 喜欢。
- 博主昵称：多米聊ai；可见标题片段：「GitHub项目又爆了！一个直接对标好莱坞的导演级…」。

### 1.2 未拿到的部分（如实记录）

- 抖音作品页 / 分享页 / `iteminfo` 接口 / oembed 在本机直连均被风控剥除文案与口播，浏览器自动化通道本轮不可用；**视频口播原文、字幕、逐条提到的项目名尚未取得**。
- 因此下面的「锁定」是基于星标量级、Trending 排名、定位措辞与标题语义的匹配推断，**不是视频原话确证**；若后续拿到口播转写，需回核对一次。

### 1.3 候选核实（GitHub API 实测，2026-12-12）

| 候选 | 仓库 | 星标 / fork | License | 定位（API description 原文） | 最近 push | 判定 |
|---|---|---|---|---|---|---|
| **OpenMontage**（正主候选） | `OpenMontageInc/OpenMontage` | 87,071★ / 11,945 fork / 380 issues | **AGPL-3.0** | "World's first open-source, agentic video production system. 12 production pipelines, 100+ tools, 700+ agent skill and production-knowledge files. Turn your AI coding assistant into a full video production studio." | 2026-12-11 | 最匹配「又爆了 / Trending #1 / 导演级制片 / skills 多」 |
| ViMax（备选） | `HKUDS/ViMax` | 13,420★ / 2,034 fork | MIT | "ViMax: Agentic Video Generation (Director, Screenwriter, Producer, and Video Generator All-in-One)" | 2026-12-11 | 四角色多 agent 框架，报道时间线偏旧，星标量级与「又爆了」不符 |

- OpenMontage 官网：https://www.openmontage.video/ ；仓库：https://github.com/OpenMontageInc/OpenMontage
- ViMax 仓库：https://github.com/HKUDS/ViMax
- 匹配依据：OpenMontage 自述 700+ skill 文件、GitHub Trending 当日 #1、电影级预告片样片（"SIGNAL FROM TOMORROW" 科幻预告），与标题「对标好莱坞的导演级」「skills」三处线索同时对上；ViMax 偏「自编自导自演一人剧组」叙事，作为备选保留。

## 二、它是什么：agent-first 编排层，不是生成模型

**一句话**：OpenMontage 本身不生成画面，它跑在 Claude Code / Cursor / Copilot / Windsurf / Codex 这类 AI 编程助手之上——**AI 助手就是编排器**，读流水线清单 → 读阶段 skill → 调注册工具 → 自检 → 卡点等人审 → 渲染成片。没有独立的代码编排进程，编排逻辑全写在可读的 YAML 清单 + Markdown skill 文件里。

```
You: 做一条关于某主题的讲解视频
 → Agent 读 pipeline manifest（YAML：阶段/工具/评审标准/成功闸）
 → Agent 读阶段 director skill（Markdown：本阶段怎么做）
 → Agent 调 Python 工具（7 维打分选 provider）
 → Agent 按 reviewer skill 自检（schema / playbook / 成功标准）
 → 状态落 JSON checkpoint（可续跑，带决策日志与成本快照）
 → 关键创作节点停下来等人批准
 → 预合成校验闸 → 渲染（Remotion / HyperFrames / FFmpeg）
 → 成片后自检（ffprobe / 抽帧 / 电平 / 承诺兑现 / 字幕）
 → 自检通过才出片
```

依赖环境：Python 3.10+、FFmpeg、Node 22.23.4+（或 24.22.1+ / 26.12.1+）、一个能读文件跑代码的 AI 编程助手；零 API key 也能出片（本地 Piper TTS + 开放档案素材 + Remotion/HyperFrames/FFmpeg）。

## 三、流水线（pipeline_defs）：13 条清单，10 个角色导演

### 3.1 流水线清单（仓库 `pipeline_defs/`，实测 13 个 YAML）

| 流水线 | 产出 | 适用 |
|---|---|---|
| animated-explainer | 调研 + 旁白 + 画面 + 配乐的讲解片 | 科普、教程、话题拆解 |
| animation | 动效图形、动态排版、动画序列 | 社媒、产品演示、抽象概念 |
| avatar-spokesperson | 数字人主讲片 | 企业通告、培训、公告 |
| cinematic | 预告 /  teaser / 情绪向剪辑 | 品牌片、预热、宣传 |
| clip-factory | 长素材批量切排名短片段 | 长内容改社媒切片 |
| documentary-montage | 开放素材库 CLIP 检索成片的纪实蒙太奇 | 视频随笔、情绪片、真实素材 B-roll |
| hybrid | 原素材 + AI 补画面 | 现有素材加图形增强 |
| localization-dub | 字幕 / 配音 / 翻译既有视频 | 多语言分发 |
| podcast-repurpose | 播客高光转视频 | 播客营销、音谱图 |
| screen-demo | 软件录屏走查成片 | 产品演示、教程、文档 |
| talking-head | 素材驱动的出镜讲话片 | 演讲、vlog、访谈 |
| character-animation | SVG 骨骼 + GSAP 卡通角色表演 | 角色动画 |
| framework-smoke | 框架冒烟自检 | 内部测试 |

### 3.2 每条流水线的 10 个角色 director（`skills/pipelines/<name>/`）

每条流水线一套同名阶段卡，实测 10 个：

`executive-producer`（制片统筹）→ `research-director`（调研）→ `proposal-director`（提案）→ `idea-director`（立意）→ `script-director`（剧本）→ `scene-director`（分镜）→ `asset-director`（素材）→ `edit-director`（剪辑）→ `compose-director`（合成）→ `publish-director`（发布）。

统一阶段流：`research → proposal → script → scene_plan → assets → edit → compose`；manifest 里每个阶段声明：产出物、可用工具、是否需 checkpoint、默认是否人审、`review_focus`（评审关注点）、`success_criteria`（成功标准）。

### 3.3 manifest 字段样例（`cinematic.yaml` 实测摘录）

```yaml
orchestration:
  mode: executive-producer
  skill: pipelines/cinematic/executive-producer
  budget_default_usd: 2.00
  max_revisions_per_stage: 3
  max_send_backs: 3
  max_wall_time_minutes: 12
stages:
  - name: research
    produces: [research_brief]
    tools_available: [web_search]
    checkpoint_required: true
    human_approval_default: false
    review_focus: [情绪参考具体贴切, 声音/音乐方向不泛, 能力承诺诚实, ≥3 个不同方向]
    success_criteria: [schema 合法, ≥8 次网搜, 参考带 URL 与描述]
```

## 四、skills 三层知识架构（博主口中「他说的 skills」本体）

README 口径「700+ agent skill and production-knowledge files」；目录树实测（2755 个文件、未截断）分层如下：

| 层 | 路径 | 回答 | 实测文件数 | 细分 |
|---|---|---|---|---|
| Layer 1 | `tools/` + `pipeline_defs/` | 有什么能力 / 怎么编排 | 100+ 工具 + 13 清单 | tools 分 video/audio/graphics/enhancement/analysis/avatar/subtitle |
| Layer 2 | `skills/` | OpenMontage 约定与质量标准 | **175** | core 6 / creative 38 / meta 11 / pipelines 115 |
| Layer 3 | `.agents/skills/` | 外部技术深知识包 | **1,272** | provider 用法、渲染引擎、动效库、素材合规等 |

### 4.1 Layer 2 `skills/` 分组（实测）

- **core（6）**：`color-grading`、`ffmpeg`、`hyperframes`、`remotion`、`subtitle-sync`、`whisperx`。
- **meta（11，评审 / 协议层）**：`reviewer`、`checkpoint-protocol`、`creative-intake`、`onboarding`、`taste-direction`、`video-reference-analyst`、`voice-performance-director`、`skill-creator`、`capability-extension`、`bespoke-composition`、`animation-runtime-selector`。
- **creative（38）**：`cinematic`、`commercial-product-video`、`broll-planning`、`storytelling`、`short-form`、`long-form`、`typography`、`sound-design`、`video-gen-prompting`、`video-editing`、`music-gen-usage`、`image-gen-usage`、`enhancement-strategy`、`manim-usage`、`screen-recording`、`data-visualization`、`3d-world-generation` 等。
- **pipelines（115）**：见 3.2，每条流水线一套 10 张阶段卡。

### 4.2 Layer 3 `.agents/skills/` 分组（实测前几名）

hyperframes 全家桶（core 14 / animation 124 / creative 85 / media 46 / cli 8 / registry 12）、remotion-best-practices 43、remotion-to-hyperframes 92、vercel-react-best-practices 72、manimgl 111、manimce 41、motion-graphics 41、website-to-video 36、music-to-video 189、heygen 22、media-use 21、visual-style 21、avatar-video 17、vercel-composition-patterns 14、flux-best-practices 15，以及各 provider（kling-official / seedance / minimax-h3 / grok / elevenlabs / dashscope / doubao-tts / fish-audio / azure-speech 等）与 threejs / gsap / d3 / mermaid / lottie 等技术包。

### 4.3 代表性 skill 抽读结论

**`skills/meta/reviewer.md`（评审闸门协议，质量最高、最值得借鉴）**

- **CHAI 三原则**：Accurate（每条问题必须指向具体字段 / 行号 / 可见帧，禁止臆测批评）、Complete（抓到一个 critical 要同类扫一遍，别漏第二个）、Constructive（每个 critical 必须带具体修法，提不出修法就降级为 investigation）。
- **严重度四级**：`critical`（必须先修，必带 proposed_fix）/ `suggestion`（应修，带 proposed_change）/ `nitpick`（可修，润色项）/ `investigation`（真问题但定位不到修法，不阻塞）。
- **决策规则**：0 critical → Pass；≥1 critical → Revise（最多两轮）；两轮后仍 critical → Pass with warnings，不无限阻塞。
- **分阶段评审关注点**：research 看来源多样性 / 可核实性；proposal 看承诺清晰度 / 渲染器选型 / 音乐声音方案；script 看时长准确性 / 叙事弧；scene_plan 看覆盖度 / 视觉多样 / 素材可行 / 幻灯片风险；assets 看存在性 / 风格一致 / 预算；edit 看时间轴覆盖 / 音画同步 / 字幕；compose 看可播性 / 时长 / 音质；publish 看 SEO / 元数据 / 导出打包。

**`skills/core/hyperframes.md`（渲染腿选择矩阵）**

- 把 `renderer_family`（创意语法：讲解数据 / 电影预告 / 产品揭示…）与 `render_runtime`（技术引擎：remotion / hyperframes / ffmpeg）分开，提案阶段锁定，后续不得静默换腿；静默换运行时记为违约。
- 选型矩阵要点：已有 React 场景栈 / 逐词字幕烧录 / 数字人出镜 → Remotion；动态排版 / GSAP 原生动画 / 产品 promo / 官网转视频 / registry 块 → HyperFrames；纯拼接裁剪 → FFmpeg；Remotion 未装不得静默降级，须先告知。

## 五、工程化治理要点（可直接对照我们的闸门体系）

### 5.1 质量闸门

- **人审闸强制执行**：提案、剧本、分镜、素材、发布各节点默认停下等人签字；checkpoint 写入器会拒绝「未记录批准就标完成」的阶段，被替换的 checkpoint 全部留档，审计链保留到改稿之后。
- **预合成校验**：承诺违背（如宣称运动向却 80% 静帧）、幻灯片风险分临界、渲染器缺失 → 直接拦在烧 GPU 之前。
- **成片后自检**：ffprobe 校验、4 处抽帧查黑帧 / 破叠层、电平查静音 / 削波、核对承诺兑现、查字幕存在；不过检不出片。
- **幻灯片风险打分**：6 维（重复度、装饰性画面、运动偏弱、镜头意图、过度依赖排版、无支撑的电影化宣称），防「会动的 PPT」。
- **素材勘察**：用户自带素材先逐文件 probe（分辨率 / 编码 / 声道 / 时长）再做创作决策，禁止凭文件名脑补内容。

### 5.2 7 维 provider 打分选型

每个工具选择（视频 / 图片 / TTS / 音乐）过同一打分引擎，权重：任务贴合 30%、产出质量 20%、可控性 15%、可靠性 15%、成本效率 10%、延迟 5%、连续性 5%；中选 provider 与分数连同备选一起进决策日志。选择器会先把模糊 brief 扩成可打分的意图 / 风格信号，并把该 provider 依赖的 Layer 3 skill 挂出来供 agent 先读。

### 5.3 决策审计与预算治理

- **决策日志**：provider 选择、风格 / playbook、音乐、音色、渲染腿、任何降级回退，都记录备选、置信分与理由，跨阶段累积可追溯。
- **预算三段**：执行前估价 → 锁定预算 → 事后对账；模式 `observe`（只记）/ `warn`（超限告警）/ `cap`（硬上限）；单次动作审批阈值默认 $0.50，总预算上限默认 $10，均可配。

## 六、与本地军团家底对照

| 本地已有 skill / 产线 | 引擎 / 职责 | OpenMontage 对应物 | 差距 / 可借鉴视角 |
|---|---|---|---|
| `promo-film` | 124 镜头卡、BGM 拍点卡位、声音设计、逐帧验收 | cinematic / animation 流水线 + creative 镜头卡 | 本地镜头卡已在；可补「阶段评审关注点 + 决策日志」结构 |
| `v4-realistic-pack` | 口播片包装层（H/A/B/C 四模式、锚定铁律、验收清单） | talking-head / avatar-spokesperson 流水线 | 本地包装规则更细；可借鉴其 reviewer 严重度分级与两轮上限 |
| `vibe-motion-remotion` / `remotion-motion` | Remotion B 面动效组件与代码渲染 | remotion-composer + remotion-best-practices | 本地组件库在补；其 Remotion↔HyperFrames 迁移矩阵可参考 |
| `hyperframes-video` / `hyperframes-from-ref` | HTML 时间轴脚本 JSON → 确定性 MP4 | HyperFrames 全家桶 Layer 3 | 本地已有腿；不重复引入其 124 个动画知识包 |
| `viral-edit-creed` | 结构节奏、前三后二、完播门槛、配方索引 | creative/short-form · long-form · broll-planning | 本地节奏门槛已成体系；可对照其 slideshow 风险 6 维打分 |
| `demo-explainer` / `dh-explainer` | 科普讲解片骨架与素材 | animated-explainer 流水线 + research-first 阶段 | 可借鉴「写稿前先 15–25 次网搜落调研简报、逐条标出处」 |
| `h3-digital-human` | 本地 H3 数字人出片与锁脸 | avatar-spokesperson / talking-head | 其 avatar/lip-sync 工具链（SadTalker/MuseTalk/Wav2Lip/Kling）为云端或备选，本地走自有 H3 腿 |
| 质检闸门（`video_gate.py` / qc_motion_gate） | 结构关 / 素材关 / 抖动门禁 | reviewer skill + 预合成 / 成片后自检 | 可补「critical/suggestion/nitpick/investigation」分级记录与可追溯决策日志 |

**结论**：OpenMontage 与本地体系**大面积重叠**（Remotion / HyperFrames / FFmpeg / 讲解片 / 品牌片 / 口播 / 字幕 / 混音都已在做），它的增量不在「多出某种生成能力」，而在**编排层的工程纪律**：manifest 声明阶段与闸门、skill 分层、评审协议、打分选型、决策审计、预算与降级治理。

## 七、许可与合规红线（取用前必读）

### 7.1 许可证：AGPL-3.0（强 copyleft，不可整包照搬）

- OpenMontage 为 **GNU AGPLv3**：任何通过网络对外提供服务的衍生作品，都必须向用户开源完整对应源码；AGPL 传染性比 GPL 更强。
- **军团仓库只沉淀选型目录与判据，不复制其源码 / 配置 / 资产文件**进 `skills/`、`vendor/`、`upstream/`；借鉴仅限方法论与工序思路。确需参考某份文档级 skill，临时克隆到临时项目，挑要点重写进本地规则，并保留出处与 LICENSE 标注。
- 注意另有同名 fork `charliewwdev/OpenMontage`（113★，AGPL-3.0，短剧 / 短视频工坊）与 `47thtechcorner/RayCodes_OpenMontage`（85★），均非正主，纳入前先核 owner 与许可。

### 7.2 云端 provider 依赖：与本机零积分红线冲突

- OpenMontage 默认接大量付费云 API：fal.ai（FLUX / Veo / Kling / MiniMax）、Atlas Cloud、Kling 官方、Seedance Ark、HeyGen、Runway、Veo 3.1、Grok、ElevenLabs、OpenAI TTS、Suno、Google TTS 等；示例成片成本 $1.33–$5。
- 按本军团硬规则：**一切图片 / 视频生成只用本机 Muse / ComfyUI / H3，禁云端生图生视频；不接付费官方 API 腿**。若借鉴其编排层，provider 选择层只能挂本地腿（本地 WAN 2.1/2.2、Hunyuan、CogVideo、LTX、本地扩散、Piper/本地 TTS、FFmpeg、Remotion、HyperFrames），云端条目只留作能力对照、不接密钥。
- 其零 key 免费腿：Piper 离线 TTS、Archive.org / NASA / Wikimedia / Pexels / Unsplash / Pixabay 开放素材、Remotion / HyperFrames / FFmpeg 本地合成——这部分口径与我们一致。

### 7.3 沿用既有内容红线（不因其样片口径放松）

- TTS 只用于旁白 / 说明，不用于第一人称老板自述；不抓网红 / 明星 / 素人录音做声音克隆；声音出片仍过本地 `voice_clean.py` 房间模式。
- 片内不出现域名 / 二维码 / 电话 / 微信 /「看主页」话术，只露品牌名；AIGC 标识在发布页勾选，片内不打字样。
- AI 生成图不得作为实力证据；本地实体 / 工厂类主画面必须实拍。

## 八、可借鉴清单（只取方法，不搬源码）

1. **评审协议 CHAI + 四级严重度**：落到本地闸门记录格式——每条 finding 必须指到具体帧 / 字段，critical 必带修法，两轮上限，超时 Pass with warnings。
2. **manifest 式阶段声明**：每条流水线在配置里写清产出物 / 可用工具 / 人审点 / 评审关注点 / 成功标准，替代口头工序。
3. **research-first 阶段**：写稿前先做多源网搜（YouTube / Reddit / 新闻 / 学术），落带出处的调研简报，再写脚本，防幻觉事实。
4. **render_runtime 锁定不可静默换腿**：提案阶段定渲染腿并写进决策日志，降级必须先告知，禁止静默回退。
5. **7 维选型打分表**：把现有 provider 选择从「顺手用」改成带权重打分 + 备选留痕。
6. **幻灯片风险 6 维**：重复 / 装饰 / 弱运动 / 镜头意图 / 排版依赖 / 无支撑电影化宣称，可并入现有 slideshow 门禁。
7. **参考片拉片流程**：贴一条喜欢的视频 → 分析转录 / 节奏 / 场景 / 关键帧 / 风格 → 保留节奏与钩子结构、换题材与视觉 → 先估成本再全量生产（对应其 `video-reference-analyst`）。
8. **预算三段（估 / 留 / 结）+ 单次阈值**：本地虽多为零成本，也可给付费 API 候选设硬上限与审批点。

## 九、不建议照搬 / 风险点

- **AGPL 传染**：整仓克隆进军团工程再二开，会把衍生作品拖进 AGPL 开源义务；只看不抄。
- **节点栈偏重**：Python 3.10+ / Node 22.23.4+ / FFmpeg，且重度依赖一个外部 AI 编程助手当编排器；本地编排已有军团自有调度，不换底座。
- **渲染引擎重复**：其 Remotion / HyperFrames 与本地既有腿重叠，不引入其二封装备件。
- **云端成本模型**：示例按 $0.15–$5/条估算，与本机零积分路线不符，只参考其成本字段结构。
- **样片口径需过滤**：其宣传片多用云生成镜头与英文旁白；本地沿用「科普为主、实拍为主画面、本地 TTS 旁白」口径。

## 十、取用建议（下一步）

1. **本轮不克隆整仓**：AGPL + 云端依赖 + 与本地引擎重复，整仓落地无收益。
2. 若后续要借鉴某一份具体 skill（优先级：`meta/reviewer.md` → `meta/voice-performance-director.md` → `creative/broll-planning.md` → `core/hyperframes.md` 选型矩阵），按 `vibe-motion-remotion/references/open-source-catalog.md` 流程：临时克隆 → 只挑文档要点 → 重写进本地规则 → 记录出处与许可标注。
3. 待拿到该抖音作品口播转写后，回填本文件 1.2：核对视频是否还提到 ViMax / AdCraft / HyperFrames / 其他仓库，避免漏项。

## 附：核实出处

- 仓库元数据：https://api.github.com/repos/OpenMontageInc/OpenMontage
- 目录树：https://api.github.com/repos/OpenMontageInc/OpenMontage/git/trees/main?recursive=1
- ViMax 元数据：https://api.github.com/repos/HKUDS/ViMax
- 官网：https://www.openmontage.video/
- 作品页：https://www.douyin.com/video/7716489189168090419
