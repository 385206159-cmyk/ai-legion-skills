# v4 写实包装 · 就绪度与缺口评估（2026-12-11）

> 评估对象：从博主「田一丁」私域 v4 写实包装包沉淀进本地的全部资产。
> 方法：核对仓库 skill 现状 → 实测本机解释器/依赖/系统库 → 对照本地 Remotion 组件家底与产线对接链。
> 合规：私域学习资料，vendor 原件不入库、不对外分发；本文只写结论与判据。

## 1. 三条产线腿现状

| 腿 | 职责 | 状态 | 依据 |
|---|---|---|---|
| 规矩层 | 四模式、钩子、节奏、设计系统、验收清单、竖版换算 | ✅ 立即可用 | 本 skill 的 SKILL.md + vertical-9x16.md；`viral-edit-creed` 两份 references |
| 代码动效腿（Remotion/node） | B 面动效、大字钩子、卡片、转场、图表 | ✅ 就绪 | `vibe-motion-remotion`：7 个上游子技能 + kinetic-kit + 4 条业务样例；node v22 / pnpm 可用 |
| 人像腿 | 真人/数字人出镜、口型 | ✅ 走既有链 | `h3-digital-human` / `local-biz-video`，本包装不替代 |
| 上游 Python+Cairo 引擎 | 按 ASR 锚点自动叠字/卡/板/窗 | ✅ 环境就位（待素材） | 见第 3 节；依赖/Cairo/模型探针通过，端到端出片待本期口播原片 |
| ASR 时间戳腿 | 元素时刻由识别锚点算出 | ✅ 本地可接 | 引擎内置 SenseVoice int8 onnx 已下载载入；另有 py311 `sherpa_onnx` 本地听写腿兜底 |
| 人像遮罩资源 | "字在身后"的 RVM alpha | ✅ 资源在位 | vendor `运行资源/assets/rvm_mobilenetv3_fp32.onnx`；四套字体同目录 |

## 2. 23 配方 / 6 语义组件与本地家底覆盖对照

图例：✅ 本地已有等价能力；△ 可在现有组件上拼装；❌ 暂无对应，仅作思路参考。

| 上游配方 | 本地对应 | 覆盖 |
|---|---|---|
| 1 大字逐字入场与延后扫光 | kinetic-kit 大字钩子 + light-spotlight 扫光 | ✅ |
| 2 圆弧与勾线分阶段完成 | pixel2motion `LineDraw` / SVG 描边 | ✅ |
| 3 印章落定与扩散反馈 | `StampSeal` 原语（回弹落定 + 双圈扩散环） | ✅ |
| 4 七层柔和阴影 | Remotion/CSS 投影，通用能力 | ✅ |
| 5 图标跨镜头进入结论行 | 3d-ticker / 图标 motion | △ |
| 6 真实窗口裁切与源坐标高亮 | wechat-2d + 真实截图裁切 | △ |
| 7 截图坐标映射与焦点交接 | 无专门组件 | △ |
| 8 节点移动时连线同步更新 | 无（节点连线图） | ❌ |
| 9 评级落位与结论归档 | `RatingRow` 原语（分段点亮 + 结论归档条） | ✅ |
| 10 正负面评价心形变化 | 无 | ❌ |
| 11 警示与多个状态卡 | `StatusCardStack` 原语（错峰 + 状态色条） | ✅ |
| 12 总结卡主次高度与错峰 | `StatusCardStack` 原语（主卡更高更亮，次卡矮） | ✅ |
| 13 光标点击与关注状态切换 | `CursorClick` 原语（滑入 + 脉冲 + 状态翻转） | ✅ |
| 14 对话输入等待滚动与重点词 | wechat-2d 对话演示 | ✅ |
| 15 贝塞尔曲线路径 | `LineDraw` 路径绘制 | ✅ |
| 16 资料到产出三步转换 | 三步信息卡拼装 | △ |
| 17 标签归档与真实完成数反馈 | 无 | ❌ |
| 18 参数控件与预览同步 | 无 | ❌ |
| 19 透明层叠加过程演示 | Remotion alpha 通道 + ffmpeg overlay | ✅ |
| 20 视线聚焦与形状连续转场 | `MaskReveal` / `Spotlight` | △ |
| 21 设置界面状态驱动绘制 | 无 | ❌ |
| 22 文件扫描逐项检查 | 无 | ❌ |
| 23 编排表扫描修改与确认 | 无 | ❌ |

6 个语义组件（因果接力 / 条件分流 / 证据聚焦 / 筛选留存 / 修改前后核对 / 反馈闭环）：本地无现成组件，属**思路层**；需要时在 kinetic-kit 原语上 props 化实现，不照搬上游函数。

**覆盖结论**：钩子大字、路径描边、扫光、对话、透明叠加、进度/对照条，以及印章落定、状态卡错峰、光标点击翻转、评级归档四类原语已可直接出片；连线图、心形、设置面板、文件扫描类属 B 档思路，现阶段不复刻。

## 3. 环境缺口实测（本机 DESKTOP-E82BS6A，2026-12-11；P2 已闭环）

| 依赖项 | 上游期望 | 实测（已补齐） | 结论 |
|---|---|---|---|
| Python 版本 | 上游指定 Python312 | 已用户目录安装 3.12.8；隔离 venv 建于 vendor `运行资源/.venv`（py311 装 numpy 2.5.4 不可行，上限 2.4.6） | ✅ |
| 依赖 pin 版本 | pycairo 1.29.2 / numpy 2.5.4 / Pillow 13.0.0 / opencv-python 5.0.0.93 / onnxruntime 1.20.1 | venv 内一次装齐 | ✅ |
| Cairo 后端 | 画布绘制核心 | pycairo win wheel 自带 cairo DLL；1920×1080 ARGB32 离屏画底/黄块/圆角卡并 `write_to_png` 出图，numpy↔cv2 编码往返 True；系统 `libcairo-2.dll` 缺失不影响 | ✅ |
| ASR 语音模型 | SenseVoice int8 onnx + tokens | 已从 HF 下载到 vendor `运行资源/asr/`：`model.int8.onnx` 228.2MB、`tokens.txt` 25055 条；`InferenceSession` 载入成功，metadata `neg_mean`/`inv_stddev`/`lfr_window_size=7`/`lfr_window_shift=6` 可读，输入 `x/x_length/language/text_norm`、输出 `logits`；prep 全链路（16k 单声道 → fbank/LFR → 推理 → 逐字时间戳）已用现有 30s 成片实测出 11 句时间线、94 token，识别错字与预期一致（LINES 照抄再纠正） | ✅ |
| RVM 抠图模型 / 四套字体 / 结尾卡 | 遮罩与排版资源 | vendor `运行资源/assets` 在位（`models/rvm_mobilenetv3_fp32.onnx` 14.98MB、六套字体、`tyd_outro.py`）；`config.py` 的 `ASSETS`/`ASR_DIR` 已指本地路径；RVM 前向探针通过：单帧 fgr(1,3,H,W)/pha(1,1,H,W) 形状正确，递归状态 r1i~r4i 用 zeros 占位、第二帧回传上帧状态无 shape 错，pha 范围 0~0.84 无 NaN/越界；六套字体 PIL 逐个载入解析正常、族名与中文 bbox 正确 | ✅ |
| 引擎模块冒烟 | 核心库可 import | `config`/`lib`/`build_reel`/`reel_tail`/`make` 可导入；matte 的 RVM 文件报错已消除 | ✅ |

> 结论：**Python+Cairo 引擎环境已就位，依赖、Cairo 离屏渲染、ASR/RVM 模型均可加载**。冒烟剩余的 `meta.json` / `streams` 类报错均为运行期缺本期口播原片与构建产物（需先 `prep.py` 抽帧出 ASR 时间戳，再 `make.py build` 生成 `_work/meta.json`），不是环境缺包。端到端跑出完整成片待有本期素材后按 `prep → build → matte → dry → final` 执行。
>
> 边界：venv、模型、RVM、字体、vendor 上游源码全部在 `vendor/`（gitignore 排除），**不入库、不分发**；入库的只有 skill 文档与 Remotion 组件源码。

## 4. 资产重复与收敛建议

现状：同一套 v4 规矩在两处各写了一份——
- 操作层：`v4-realistic-pack/SKILL.md`（锚定铁律、设计系统、音效、踩坑、本机缺口、竖版换算）；
- 规矩层快照：`viral-edit-creed/references/v4-packaging-creed.md`。

两份并存有**日后漂移**风险。收敛原则：
- **单一维护面在 `v4-realistic-pack`**（工程操作层）；creed 侧只保留链接与边界，不重复抄数值表。
- `motion-recipe-index.md`（6 组件 + 23 配方目录）是独有资产，挂在 creed 第十二节，pack 侧互链回该索引。
- 后续改数值/规矩，只改 pack 操作层；creed 快照不再单独维护细节。

## 5. 对接本地产线（固定顺序）

`H3 数字人出片（1080×1920）→ 逐字时间戳（本地 sherpa-onnx 或引擎内置 SenseVoice 腿）→ 四模式排版（Remotion 腿 / 上游 Cairo 引擎；两条腿环境均已就位，按片型选）→ 五轨混音 → 过 viral-edit-creed 节奏与留存门槛 → 才进 pub_queue`

- 人像遮罩：RVM onnx 已在位，可出 alpha 做"字在身后"；也可走 `birefnet-gpu-matte`。
- 面朝方向定卡片侧：人物偏左 → 卡放右下；偏右 → 卡放左下。
- 竖版坐标/字号/安全区以 `vertical-9x16.md` 为准。
- 片型判定走哪条腿（Cairo 引擎 / Remotion / HyperFrames / 人像实拍）与各腿衔接点，见 `production-routing.md`。

## 6. 优先级

- **P0 立即用**：规矩、四模式配比、钩子七要素、设计系统、验收清单、竖版换算；23 配方作为选题与动效灵感库。无需装任何环境。
- **P1 收敛去重**：按第 4 节把两份 v4 规矩的维护面归到 pack，creed 只留链接，避免数值漂移。
- **P2 复刻上游引擎（已闭环 2026-12-11）**：Python 3.12.8 隔离 venv、五 pin 依赖、Cairo 离屏渲染、SenseVoice int8 ASR 模型、RVM 模型与字体全部就位并通过探针；`config.py` 已指本地 vendor 资源。端到端出片待本期口播原片，按 `prep → build → matte → dry → final` 执行。
- **P3 补 Remotion 组件（已闭环 2026-12-11）**：对照 23 配方覆盖表，把高频缺口动效补成 props 化原语（印章落定、状态卡错峰、光标点击、评级归档）；连线图/心形/设置面板/文件扫描类 B 档思路本轮不复刻。
