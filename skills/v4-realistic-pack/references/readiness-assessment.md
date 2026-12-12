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
| 上游 Python+Cairo 引擎 | 按 ASR 锚点自动叠字/卡/板/窗 | ✅ 竖版探针已端到端出片 | 第 3 节；常量/滤镜/字幕层已竖版化，探针片跑通 prep→build→matte→dry→final，1080×1920/60fps/828 帧/13.80s，遮罩盖回正常；剩余 BOARDS/卡片/Outro 竖版 story 编排 |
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

> 结论：**Python+Cairo 引擎环境已就位，依赖、Cairo 离屏渲染、ASR/RVM 模型均可加载**。冒烟剩余的 `meta.json` / `streams` 类报错均为运行期缺本期口播原片与构建产物（需先 `prep.py` 抽帧出 ASR 时间戳，再 `make.py build` 生成 `_work/meta.json`），不是环境缺包。
>
> **画布方向（2026-12-12 实测闭环）**：上游引擎原为横版 `1920×1080` 硬编码。本轮在本机 vendor 内完成常量层竖版适配（未入库）：`lib.py`/`reel_head.py`/`matte.py` 的 `W,H` 改为 `1080,1920`；`DEC` 输入缩放滤镜、`prep.py` 的 face 参考网格与缩略尺寸、`reel_tail.py` 字幕中心 `960→W/2`、底部安全区 `H-86→H-220`、`occlude` 高度上限均跟随竖版；`ENC`/`mux`/`run_all` 无写死尺寸。组件函数坐标无关可复用。
>
> **探针实测结果**：以 `dh_v6_final.mp4`（1080×1920、60fps、带 aac）跑通 `prep → build → matte → dry → final`——ASR 出 8 句时间线，成片 `1080×1920 / 60fps / 828 帧 / 13.80s`，帧数校验通过，响度 -16.9 LUFS、真峰值 -4.8 dBFS；抽帧目检人物满幅无黑边无拉伸，字幕在距底 220px 安全区居中、错字纠正生效；挂一个 BEHIND 大字区间后 RVM 出 116 张 `1080×1920` 遮罩，人物脸/西装被正确盖回字层之上。
>
> **干净底板接入探针（2026-12-12 实测闭环）**：取唯一干净且带人声音轨的 `voice_test`（原 768×1344，先 ffmpeg `scale=1080:1890,pad=1080:1920:0:15:color=0x12171C` 补边到竖版），再跑 `prep → build → matte → dry → final`——ASR 出 2 句时间线，成片 `1080×1920 / 24fps / 124 帧 / 5.17s`，帧数校验 124=124，响度 -18.6 LUFS、TP -4.3 dBFS；3 条字幕锚点全命中，BEHIND「12 年老店」遮罩 47 帧把人物脸/西装盖回字层之上，抽帧目检无拉伸无崩帧。**画幅注意**：方图/竖长图进引擎前必须先 pad 补边到 1080×1920；引擎 `DEC` 会把输入硬缩放到画布，不补边会横向压脸。该探针为历史测试素材，不对外。
>
> **剩余缺口（正式期 story 编排层，非引擎阻塞）**：①`BOARDS` 切换板、`PILLS` 胶囊行、`FRONT` 卡片与 `tyd_outro.py` 结尾卡仍是横版坐标/尺寸，正式期按 `vertical-9x16.md` 竖版区域重排（组件可复用，布局在每期 `story.py`）；②边条默认值已改竖版（`left_scrim x1=360`/`right_scrim x0=720`/`top_scrim y1=1150`，右下水印 `H-44` 跟随 H）；`spoiler` 卡常量、`header` 顶部 y、`tyd_outro` 整套仍是横版布局，正式期重排清单见 `vertical-story-template.md` 第 4.2 节；③底板：探针片自带旧包装字幕，不可对外；本机干净竖版口播底板家底已逐项核查，结论与正式期取件顺序见上方「底板来源核查（2026-12-12）」小节。
>
> **A 机分担评估（2026-12-12 实测）**：A 机 `DESKTOP-N58VTC3`（双网卡 `192.168.3.100` / `192.168.50.3`）心跳新鲜、8188 ComfyUI 正常、3060 12G 空闲约 9.57G；硬件 i7-4790K（4 核 8 线程）、31.8G 内存、Win10 IoT LTSC 19044。**当前为零 v4 环境**：仅 Python 3.11.9（无 3.12），无引擎副本、无 Cairo/onnxruntime 依赖、无 ASR/RVM 模型与字体。适配判断：v4 腿全程纯 CPU（Cairo 离屏 + onnxruntime CPU + ffmpeg），GPU 用不上、内存充足，理论可复现本机探针闭环；但 4790K 单核弱、4C8T 并行有限，逐帧渲染偏慢；远程只有 `_acmd` 脚本文件队列 + SMB，无 SSH/WinRM；且属办公机，进程必须无窗口后台、限并发。**分配结论**：本机（B 机）承担 prep/build/dry/预览/验收等交互段；A 机仅在本机 CPU 长期被占、需夜间批量排队时，分担 matte 逐帧抠像与 final 分段渲染；当前不在 A 机部署 v4 环境。

> **底板来源核查（2026-12-12 本机实测）**：v4 引擎输入必须是「已初剪、带人声音轨的竖版口播成片」——`prep.py` 要从底板抽 `voice.wav`（混音源）并跑 ASR 出逐字锚点。本机现有素材逐项抽帧 + 流核对，结论分三类：
> - **不可用（已包装成片）**：`F:\cc\vp\tmp\dh_test\` 全部 dh_v3/v4/v5/v5v/v5_final/v6_clean/v6_final、dh15_*、film*_silent，以及 `vp\tmp\mx45`、`vp\tmp\hf_final` 下各 renders——人物半身干净，但下半部都烧录了同一套旧黑底包装卡（标签「外贸独立站·佑心宁容」+ 主标 + 卖点条，部分片尾带域名），属成片不是底板；旧卡为不透明黑底覆盖，无法干净还原被遮住的身体，不做去字幕处理。
> - **不能单独喂引擎（无音轨画面段）**：ComfyUI `output\h3dna\`、`output\dhx\` 下全部 768×768（个别 768×1344）H3 直出人像段——画面干净无字幕，但**普遍无音轨**（H3 只出画面，配音由后期 `voice_clean` 单独合成）；引擎 `prep` 抽不到 voice.wav、ASR 无输入，不能直接当底板。
> - **唯一可试探针**：`output\h3dna\voice_test_00001_.mp4`（768×1344、24fps、124 帧、5.17s、aac，-18.8 LUFS / TP -4.3 dBFS），画面干净、带人声音轨、ASR 可出锚点；历史火锅店测试片，仅用于引擎接入冒烟，不对外。
> - **正式底板来源**（库里暂无现成件，到正式期按序取）：① H3 链路新出人像段配最终定稿配音（音轨先行，改配音必须重出画面）；② 真人手机录口播（本地实体/门店片首选，允许方言口误）；③ 员工代录真人音。TTS 只用于旁白/说明，不用于第一人称老板自述。

> **配音通道选型（2026-12-12 全网检索 + 本机实测）**：合规红线——不抓网红/明星/素人网络录音做声音克隆（民法典声音权参照肖像权，平台可判搬运侵权、封号）；可商用的只有模型自带预设音色、Voice Design 描述生成音色、明确可商用开源语料。各通道现状：
> - **edge-tts 微软神经音色（当前样板采用）**：ComfyUI venv 已装 `edge_tts 7.3.1`，在线合成、秒出、几乎不占 CPU；中文男声 `zh-CN-YunyangNeural`（云扬，沉稳专业）/ `YunjianNeural`（云健，浑厚）/ `YunxiNeural`（云希，清亮青年）/ `YunxiaNeural`（云夏，年轻）；女声 Xiaoxiao/Xiaoyi。调用 `edge_probe.py --text --voice --out`，出音后必须再过 `voice_clean.py --mode room` 补房间底噪与早期反射。
> - **CosyVoice-300M-SFT（本机离线兜底）**：Apache-2.0，自带「中文男/中文女/日语男/粤语女/英文女/英文男/韩语女」预设，零参考音；模型在 `F:\cc\vp\models\CosyVoice-300M-SFT`，源码 `CosyVoice-main`，`CosyVoice.inference_sft(text, spk_id)`。实测短句 CPU rtf≈0.93；**长句在本机 CPU 被常驻进程抢核时极慢**（31 字 7 分钟未出，已弃用该路出长片）。
> - **VoxCPM2（OpenBMB，2026-12-12 环境已落地 + CPU 探针实测）**：Apache-2.0 可商用，2B，Voice Design 括号描述即可生成新音色（不对应任何真人，归"模型生成音色"合规类），30 语种 + 9 中文方言，原生 48kHz。本机现状：
>   - 环境：独立 venv `F:\cc\vp\models\voxcpm_env`（Python 3.12.8），`voxcpm 2.0.3`；模型权重 `F:\cc\vp\models\VoxCPM2`（model.safetensors 4.37G + audiovae.pth 359.5M + tokenizer，共 4.73G，ModelScope `OpenBMB/VoxCPM2` 拉取）。
>   - 接口：`from voxcpm import VoxCPM`；`VoxCPM.from_pretrained(本地目录, load_denoiser=False, device="cpu", optimize=False)`；`model.generate(text=..., cfg_value=2.0, inference_timesteps=10)`；采样率取 `model.tts_model.sample_rate`。Voice Design 写法：`text="(年轻男性，声音沉稳克制，语速适中)正文"`。
>   - 实测（CPU，无 CUDA）：加载 23.0s；一句 13 字短句生成 47.2s、出 3.04s 音频，**RTF≈15.5**（2B diffusion AR，CPU 长片不可用，仅够短句验证）；输出 48k 单声道，peak 0.992、-20.1 LUFS、TP -0.1 dBTP，出音后仍须过 `voice_clean.py --mode room` 压峰补底噪。
>   - **GPU 高质量出声待办**：当前 venv torch 为 `2.15.0+cpu`，需换装 cu128 轮子（对齐 ComfyUI venv 的 torch 2.8.0+cu128 / CUDA 12.8）；推理约需 8GB 显存。本机 16G 卡被 8190 ComfyUI 常驻占约 13.3G、空闲约 3G，显存空闲（≥8G）前不跑 GPU 推理；届时 GPU 音色优先于 edge 用于正式片。
>   - 已验证坑：transformers 5.27.1 当前可正常加载与生成；若后续报兼容错，降 `transformers<5`。torchcodec 1.0.0 / funasr 1.4.29 / wetext 0.2.1 在 Windows 均有可装 wheel。
> - **暂不优先：IndexTTS-2.5（B 站 IndexTeam）**：0.8B、中文 MOS 高、情绪可控，但走零样本克隆（需合规参考音），license 为 Bilibili Model Use License（非纯 Apache）；无合规参考音前不引入。
>
> **干净底板 + 配音样板探针（2026-12-12 本机闭环）**：取现有干净 H3 段 `v2hook_00001_.mp4`（768×768/24fps/141帧/5.875s，无音轨）；edge 云扬出配音 → `voice_clean --mode room` 得 `vo_clean.wav`（6.75s/48k 单声道）；ffmpeg `scale=1080:1890,pad=1080:1920:0:15:color=0x12171C,tpad=stop_mode=clone:stop=30` 合成 `clean_base.mp4`（1080×1920/162帧/6.751s，h264+aac）。再走 `prep → build → matte → dry → final`：成片 `clean_base_v4probe_1080x1920.mp4`，1080×1920/24fps/162帧/6.75s，帧数校验 162=162，响度 -18.2 LUFS、TP -4.8 dBFS；4 条字幕锚点全命中，BEHIND「内容先行」48 张遮罩把人物脸/西装盖回字层之上，抽帧目检无拉伸无崩帧。**已知限制**：旧 H3 画面配新配音，口型未严格同步（H3 铁律：改配音必须重出画面）；此样板只验证「干净底板 → 包装」链路，不验收音画同步。正式同步片必须音轨先行（配音定稿）后再提 H3 画面。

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
- **P2 复刻上游引擎（环境闭环 2026-12-11；竖版探针闭环 2026-12-12）**：Python 3.12.8 隔离 venv、五 pin 依赖、Cairo 离屏渲染、SenseVoice int8 ASR、RVM 模型与字体就位；常量/滤镜/字幕层已竖版化，探针片端到端出 1080×1920 成片、遮罩盖回正常。正式期按 `prep → build → matte → dry → final` 接干净底板，BOARDS/卡片/Outro 按竖版区域编排。
- **P3 补 Remotion 组件（已闭环 2026-12-11）**：对照 23 配方覆盖表，把高频缺口动效补成 props 化原语（印章落定、状态卡错峰、光标点击、评级归档）；连线图/心形/设置面板/文件扫描类 B 档思路本轮不复刻。
