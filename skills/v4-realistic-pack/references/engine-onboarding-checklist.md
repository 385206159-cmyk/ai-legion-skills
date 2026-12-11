# Cairo 引擎接入操作卡（每期照单执行）

> 适用：已有一条**已初剪、已带 BGM 的口播原片**，要用上游 Python+Cairo 引擎自动叠钩子/卡片/讲解板/身后字/字幕与合成音效。
> 环境与依赖就绪状态见 [`readiness-assessment.md`](readiness-assessment.md) 第 3 节；规矩数值（四模式、锚定、设计系统、混音参数、验收清单）回链 [`../SKILL.md`](../SKILL.md)，本卡只列**每期要填什么、按什么顺序跑、每步看什么判据**。
> 合规边界：vendor 源码/模型/字体/venv 不入库；本卡不拷贝上游函数实现。

## 1. 环境前置（一次就位，勿每期重配）

- 解释器：`运行资源\.venv\Scripts\python.exe`（Python 3.12.8）；五 pin 依赖已装。出片一律用这个 venv，不要往 py311 装。
- `ffmpeg.exe` / `ffprobe.exe` 已在 PATH（`C:\Tools\ffmpeg\bin`）。
- ASR：`运行资源/asr/`（`model.int8.onnx` + `tokens.txt`）；RVM：`运行资源/assets/models/rvm_mobilenetv3_fp32.onnx`；字体：`运行资源/assets/fonts`。
- 上游工程代码：`原始套件\模板工程\_工程代码\`；`config.py` / `story.py` 每期改，其余引擎脚本不动。
- 已实测（2026-12-12）：引擎常量/滤镜/字幕层已竖版化（1080×1920）；探针片跑通 `prep → build → matte → dry → final`，成片 1080×1920/60fps/828 帧/13.80s，帧数与响度校验通过，RVM 竖版遮罩盖回正常。剩余仅 BOARDS/卡片/Outro 的竖版 story 编排（组件可复用）。

## 2. 每期接入流程

> 工作目录约定：命令在 `_工程代码` 目录下跑，解释器用 venv python。ROOT = `模板工程\`（原片与 `素材\` 放在这里）。

### 步骤 0 · 备素材
- 把本期原片放进 ROOT；把图片 / GIF / 演示视频放进 ROOT 的 `素材\` 目录。
- 真实界面截图、官方 logo 必须用原件；AI 生成图不得充当实力证据。

### 步骤 1 · prep（每期跑一次，抽音轨 + ASR 时间戳 + 素材转码）
```
python prep.py
```
产出：
- `_work/voice.wav`（原采样率，供混音）、`_work/voice16k.wav`（16k 单声道，供识别）；
- `_work/asr.json`（逐字带时间戳）、`_work/timeline.txt`（按停顿成句，**写锚点时逐字照抄这份，含识别错字**）；
- 图片 → `_work/img/<名>.png`；GIF/视频 → `_work/clips/<名>/f_00001.jpg`（30fps，宽 ≤720），另出 `clips_preview/<名>.jpg` 拼图；
- 抽 4 帧 → `_work/face.jpg`（用来定 `config.FACE`）；测原片响度/真峰值（用来定 `config.LIMIT`）。

### 步骤 2 · 填 `config.py`
字段逐项填好（见第 3 节表）。`FPS` 必须与 prep 打印的原片帧率一致；`FACE` 看 `face.jpg` 定；`LIMIT` 按原片真峰定。

### 步骤 3 · 写 `story.py`
按四模式分段：每段 = 锚点 `w()` + 段落区间 + 绘制函数 + 注册到 `BEHIND`/`FRONT`/`BOARDS` + 音效（见第 4 节骨架）。
布局坐标一律按竖版 `1080×1920` 区域/字号/安全区，见 [`vertical-9x16.md`](vertical-9x16.md)；不要照搬上游示例期的横版像素值。
可直接复制照填的竖版骨架（H/A/B/C 四段、坐标已预填）：[`story_vertical_template.py`](story_vertical_template.py)；组件签名与横版残留点备忘：[`vertical-story-template.md`](vertical-story-template.md)。

### 步骤 4 · build（拼 reel + 锚点校验 + 写 meta）
```
python make.py build
```
- 自动拼 `reel.py`；把 `story.py` 里所有 `w('词')` 拿去识别文本里查：查不到直接报错退出；同词多次出现会提示取了第一次（要后面那次用 `w('词', after=锚点)`）。
- 通过后写 `_work/meta.json`（含 behind/boards 区间、dur、fps）。

### 步骤 5 · 预览目检（改完文案/版式先看帧，不渲整片）
```
python make.py preview 2.6,4.3,17.5     # 指定时间点拼图 -> _work/preview.jpg
python make.py sheet 2.5                 # 全片每隔 2.5s 一张 -> _work/sheet_*.jpg
```
身后字区间若还没遮罩，预览里字会盖人；先跑步骤 6 `matte`。

### 步骤 6 · matte（身后字人像遮罩，已有自动跳过）
```
python make.py matte
```

### 步骤 7 · dry（逐帧试跑，不出画面）
```
python make.py dry
```
任何一帧报错都会停下并打印时间；先清掉报错再进 final。

### 步骤 8 · final（混音 → 并行渲染 → 封装 → 校验 → 抽帧）
```
python make.py final 6
```
内部顺序：`dry` → `matte` → `audio`（音效总线叠加 + 过采样限幅）→ 清空 `_work/segs` → `run_all.py` 分段并行渲染 → `mux.py` 封装 → ffprobe 校验帧数/响度/真峰 → 抽 16 帧拼 `_work/final.jpg`。
- 帧数与 `dur×fps` 偏差 >2 帧会报错；真峰应 ≤ −1.0 dBFS，响度与原片差 ≤1 dB。
- 出片位置 = ROOT 下 `config.OUT_NAME`。

## 3. `config.py` 必填字段

| 字段 | 含义 | 取值依据 |
|---|---|---|
| `SRC_NAME` | 本期原片文件名（ROOT 下），也可绝对路径 | 步骤 0 放入的原片 |
| `OUT_NAME` | 成片文件名（写在 ROOT） | 自取，建议带版本/题材 |
| `FPS` | 原片帧率 | prep 打印的原片帧率；60 原片出 1080p60，30 原片写 30 |
| `FACE` | 人脸中心（竖版 1080×1920 坐标） | 看 `_work/face.jpg` 定 |
| `LIMIT` | 封装限幅 | 原片真峰 >0 dBFS 用 0.84；≤ −1 dBFS 用 0.89 |
| `MATERIALS` | `素材\` 文件名 → 代码内英文短名 映射 | 图片进 `IMG['名']`，GIF/视频进 `clip('名', 秒)`；不写则按顺序自动命名 |
| `LINES` | 字幕表 `(识别原文, 显示文本|None)` | 识别原文逐字照抄 `timeline.txt`（错字也照抄）；显示文本再纠正错字/加标点；正式期末条为「拜拜」；无收尾词时引擎按末字时刻兜底（已容错） |

## 4. `story.py` 写法骨架（对照示例期改写）

可直接复制到 `_工程代码\story.py` 的竖版可运行骨架见 [`story_vertical_template.py`](story_vertical_template.py)；下列为规则要点。

- **锚点**：`T = w('识别词')`；同词多次出现用 `w('词', after=某锚点)` 取后面那次。
- **段落区间**：`H1 = (0.0, T_NMK - 0.1)`；段尾 0.3s 统一淡出。
- **注册**：
  - 身后层（大字在人后面）：`BEHIND.append((起, 止, 绘制函数))`
  - 前景层（卡/窗/按钮在人前）：`FRONT.append((起, 止, 绘制函数))`
  - 讲解板：`BOARDS.append((起, 止, 绘制函数, ('英文标', '中文标')))`
- **通用辅助**：顶部小标 `pill(...)`；闪白 `flash(...)`；震屏 `shake(...)`；音效 `sfx(时刻, 种类, 音量)`。
- **段类型**：H 钩子（身后大字 + 左右卡 + 左上标签）/ A 口播+卡片 / B 讲解板（全屏深色板 + 右上人像小窗 + 逐条累加）/ C 字在身后（顶白字 + 超大黄字 + 遮罩贴人回前）。配比与节奏见 SKILL.md 第 1、4 节。

## 5. 验收（final 后逐项过，不通过不许交付）

完整清单回链 SKILL.md 第 6 节；关键闸：
- build 无报错、anchors 全命中；`dur` ≈ 尾词时刻 + 3.5s。
- 开场 0–5s：大字被头挡 ≤30%；左右卡不压大字/脸/字幕；2.5s 内见"领什么 + 怎么领"。
- C 段大字可读、亮背景有 top_scrim、遮罩已生成；B 段窗口不黑屏、文字不溢出、小窗有脸；A 段至少一个元素、卡在人物空侧、同侧有 scrim。
- 字幕与录音一致、无方块字；英文小标签只用 ASCII。
- 成片画幅/帧率/帧数对齐；真峰 ≤ −1.0 dBFS、响度差 ≤1 dB；没调色、没推拉、没缩放人物。
- 交付前另过人设/服装一致性闸、静音闸、前 0.6s 见大字闸（见 SKILL.md「交付闸」）。

## 6. 常见坑速查

回链 SKILL.md 第 7 节踩坑表；高频三条：
- 锚点找不到 → `w()`/字幕表写的是文案原文而非识别原文；照抄 `timeline.txt`（含错字）。
- 动画早好几秒 → 同词多次出现取了第一次；用 `after=` 定位。
- 中文路径读图失败 → 引擎内已用 `np.fromfile + cv2.imdecode`，不要退回 `cv2.imread`。

## 7. 无原片时的回退

- 等不到本期口播原片时，同一片的包装层可先搬到 Remotion 腿（`vibe-motion-remotion`）或人工剪辑，不阻塞排期。
- 本卡只覆盖 Cairo 引擎腿；纯 B 面动效/图表/排名/对话演示走 Remotion，不露脸批量卡版走 HyperFrames，选型判据见 [`production-routing.md`](production-routing.md)。
