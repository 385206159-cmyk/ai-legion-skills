# 产线路由：片型 → 走哪条包装腿

> 本文只回答一个问题：**拿到一条片子的需求，先判走哪条腿、各腿在哪一步衔接**。
> 规矩数值（四模式配比、锚定、设计系统、音效/混音参数、验收清单）不在此重复，统一回链：
> 工程操作层 [`../SKILL.md`](../SKILL.md)；结构与留存门槛 `viral-edit-creed`；竖版换算 [`vertical-9x16.md`](vertical-9x16.md)；就绪度与环境实测 [`readiness-assessment.md`](readiness-assessment.md)。

## 1. 四条画面/包装腿定位

| 腿 | 产出 | 前置素材 | 当前状态 | 归属 skill |
|---|---|---|---|---|
| **A 面人像底板** | 真人/数字人出镜、口型对齐的底片片段 | 人物照片 + 配音 | ✅ 既有链 | `h3-digital-human`（数字人）/ `local-biz-video`（本地实体实拍） |
| **Cairo 引擎包装腿** | 在已有口播原片上，按 ASR 锚点自动叠钩子大字、卡片、讲解板、身后字（RVM 遮罩）、全程字幕与合成音效 | 已初剪、带 BGM 的口播原片；ASR 时间戳 | ✅ 环境就位，端到端待本期原片 | 本 skill（上游 Python+Cairo 复刻，vendor） |
| **Remotion 代码渲染腿** | 纯 B 面动效/卡版：对话演示、排名进度、评级、印章、状态卡、光标点击、金句扫光、作品墙；矢量清晰、props 可复用 | 真实截图/官方 logo 原件作 props；无人像也能出片 | ✅ 可出片，依赖已装并抽帧校验 | `vibe-motion-remotion` |
| **HyperFrames 卡版腿** | 脚本 JSON → 9:16 HTML 动画 → MP4；不露脸口播、录屏、聊天/参数表演示、图表、批量出片 | 脚本 JSON + 素材 | ✅ 历史交付在用 | `hyperframes-video` |

> 边界：v4 包装层不产生人像、不产生口型；人像腿也不替包装腿叠字卡。各腿产出叠进同一条成片后，仍要过统一的音画/一致性/静音/前 0.6s 见大字闸门（见 SKILL.md「交付闸」）。

## 2. 选型判据（按顺序问）

1. **片子里有没有真人/数字人出镜？**
   - 有 → A 面先走人像腿出底板；包装层再按第 2 问叠。
   - 没有（纯图文/图表/界面演示/不露脸口播）→ 直接在 Remotion 腿或 HyperFrames 卡版腿选，不进 Cairo 引擎。
2. **包装是不是要贴着人声逐句锚定、做"字在人物身后"？**
   - 是（口播原片已在手上，要逐句跟声音走、要遮罩把人贴回字前）→ Cairo 引擎腿。
   - 否（要的是可复用模板、独立 B 面片段、界面/图表/排名动效）→ Remotion 腿。
3. **是不是本地实体/工厂实拍题材？**
   - 是 → `local-biz-video`：主画面必须实拍，AI 生成图不得作实力证据，第一人称口播不用 TTS；不套数字人 v4 包装。
4. **历史同型片是否已有可复用模板？**
   - 已有（如 b04/b05 HyperFrames 卡版）→ 优先复用旧模板出片，不为补能力另起工程；只有旧模板覆盖不了的动效才上新腿。

## 3. 典型片型 → 腿路由

| 业务四线 / 典型片 | 片型 | 路由 |
|---|---|---|
| 建站 / 官网 | 数字人口播 + 成品站展示 | A 面 H3 出底板 → Cairo 引擎叠钩子/卡片/身后字；站内展示段可插 Remotion 作品墙/排名 B 面 |
| 软件 / 小程序开发 | 对话演示、功能操作演示 | 无人像演示段走 Remotion（wechat-2d / 光标点击 / 状态卡）；有人像解说则 H3 底板 + Cairo 包装 |
| 外贸独立站 | 全球覆盖、排名增长 | Remotion 地球航线/尺子进度/3D 作品墙；需要口播背书时 H3 底板叠加 |
| AI 本地化部署 | 科普讲解板、步骤清单 | HyperFrames 卡版或 Remotion 讲解板；数字人讲解走 H3 + Cairo B 段 |
| 本地实体/门店/工厂 | 成交视频 | `local-biz-video` 实拍主画面，不走数字人包装 |
| 纯科普金句 / 观点片 | 不露脸、节奏快 | Remotion 金句扫光 + 钩子原语；批量同质化选题可走 HyperFrames JSON 卡版 |
| 口碑/评价证据 | 评级、推荐结论 | Remotion `RatingRow` / `StampSeal` 原语；真实截图用原件 |

## 4. 产线衔接点（固定顺序）

```
H3 / local-biz 出底板（1080×1920）
   → ASR 逐字时间戳（引擎内置 SenseVoice；本机 sherpa-onnx 兜底）
   → 四模式排版（按第 2 问选 Cairo 引擎腿 或 Remotion 腿；历史片复用 HyperFrames）
   → 混音（音效总线 + 五轨，参数见 SKILL.md 第 5 节）
   → 过 viral-edit-creed 节奏/留存门槛 + 本 skill 第 6 节 final 清单
   → 进 pub_queue 发布
```

- **时间锚定**：元素时刻一律写 `w('识别词') ± 偏移`，不手填秒数；识别原文逐字照抄本次 `timeline.txt`（含错字）。判据见 SKILL.md 第 2 节。
- **遮罩**：RVM onnx 已在位（`运行资源/assets/rvm_mobilenetv3_fp32.onnx`），也可走 `birefnet-gpu-matte` 出 alpha；面朝方向定卡片侧（人偏左→卡右下，人偏右→卡左下）。
- **B 面片段**：Remotion/HyperFrames 出的 2–4s 片段叠进人像段后，仍要过 `sync_gate.py` 与节拍对齐闸门；透明片段先保留 alpha 用 ffmpeg `overlay` 叠层，直发再转 h264。
- **合规闸**：片内不出现域名/二维码/电话/微信/"看主页"话术，只露品牌名；AIGC 标识只在发布页勾选；客户 logo / 产品界面必须用原件，禁止拼假。

## 5. Cairo 引擎腿 vs Remotion 腿分工边界

| 维度 | Cairo 引擎腿（本 skill） | Remotion 腿（vibe-motion-remotion） |
|---|---|---|
| 触发对象 | 已有口播原片，整段包装 | 独立 B 面片段 / 纯卡版整片 |
| 时间依据 | ASR 锚点自动算时刻 | frame/props 确定性算出，无人声也可排 |
| 核心能力 | 身后字遮罩、逐句卡片、讲解板、全程字幕、合成音效 | 界面演示、图表、排名评级、钩子/权益卡、扫光、透明片段 |
| 复用方式 | 每期改 `config.py` / `story.py`，引擎不动 | 组件 props 化，换文案/状态重渲染 |
| 环境 | Python 3.12 venv + pycairo + onnxruntime（已探针通过） | node v22 + Remotion 4.0 + 本机 Chrome（已抽帧校验） |
| 端到端状态 | 待本期口播原片，按 `prep → build → matte → dry → final` | 可直接出片 |

## 6. 回退与停止条件

- Cairo 引擎端到端跑不通且短期等不到原片时，同一片的包装层可先搬到 Remotion 腿或人工剪辑，不阻塞排期；环境类问题先查 readiness 第 3 节实测值，不反复重装。
- Remotion 腿 `npm install` 连续两次失败即停（查镜像/代理）；首渲下 Headless Shell 超 10 分钟改指本机 Chrome；单段渲染超 5 分钟降 scale/帧率或拆镜。
- 任一腿产出出现闪烁/抖动/文字错位，判为确定性缺陷回改代码，不靠后期稳像糊过去。
