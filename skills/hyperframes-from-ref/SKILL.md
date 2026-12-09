---
name: hyperframes-from-ref
description: 用 HyperFrames 官方 CLI 把一条参考视频拆成结构化数据（镜头/切点/事件/色调/关键帧），再生成可改的 HTML 视频工程。当需要复刻别人的视频结构、节奏、版式，而不是从零手写 JSON 时使用。
---

# hyperframes-from-ref

把「参考视频」变成「可改工程」的两段式：先量出物理层（切点、事件、色调），再出 HTML composition。
替代从零手写 video.json。

## 何时用

- 看到一条视频想复刻它的剪辑节奏、段落结构、字幕版式、色调。
- 用户给一条 mp4/mov/link 下载下来的视频，要"按它的结构做一个我们自己的版本"。
- 已有视频要改成新题材（换人、换产品、换文案），但保留布局/动画/卡点。

## 前置（本机已具备，换机需重做）

- Node.js >= 22.19（本机 `F:\cc\products\_dsh_home\tools\node-v22.23.2-win-x64\node.exe`）
- FFmpeg 在 PATH（本机 `C:\Tools\ffmpeg\bin\ffmpeg.exe`）
- CLI 已装：`F:\cc\products\_dsh_home\hf\node_modules\hyperframes\bin\hyperframes.mjs`（hyperframes@0.10.28）
- **必须设** `HYPERFRAMES_BROWSER_PATH=C:\Program Files\Google\Chrome\Application\chrome.exe`
  不设会静默卡住（它去下载 chrome-headless-shell，十分钟无输出、无报错）。

## 一、拆结构（物理层，无需账号）

```powershell
& 'F:\AI漫剧生产线\工具\py311\python.exe' 'F:\cc\products\_dsh_home\tools\from_ref.py' <视频绝对路径>
```

产出 `F:\cc\products\_dsh_home\out\ref\<视频名>\`：

- `structure.json`：画布宽高、fps、时长、音轨、`shots`（每段起止秒）、`cut_count`、`look`（亮度/对比/饱和/色温）、事件窗口、`frames_dir`
- `frames/window-*.jpg`：每个事件窗口的帧图，用来读版式
- `raw_*.json`：各命令原始输出

底层是官方 `measure` 家族，单独也能用：

| 命令 | 给什么 |
|---|---|
| `measure probe <v>` | 尺寸、fps、时长、音轨、编码、要不要先修 |
| `measure cuts <v>` | 帧差硬切与镜头段（会区分闪光/甩镜，不算切） |
| `measure events <v> --map` | 屏幕上何时切/闪/出现/消失/变化/保持 + 声音落点 |
| `measure frames <v> --events` | 每个事件窗口的连续帧条 |
| `measure curve <v>` | 单元素运动：起点、时长、过冲、最接近的 GSAP ease |
| `measure ink <v>` | 文字/笔画的边界、字号、线宽（视频像素） |
| `measure look <v>` | 亮度、对比、饱和、黑白占比、色温 |
| `measure face <v>` / `hands` / `sync` | 人脸大小位置、手部关键点、口型音画差 |

## 二、读结构，定复刻清单

打开 `structure.json` 和 `frames/*.jpg`，逐段记四件事：这段是什么（钩子/演示/字幕/对比/踩坑/收割）、画面怎么排、字多大、色温多少。
切点秒数就是你 composition 里每个 clip 的 `data-start / data-duration`。

## 三、出工程（自动，推荐）

```powershell
& 'F:\AI漫剧生产线\工具\py311\python.exe' 'F:\cc\products\_dsh_home\tools\ref_to_project.py' `
    'F:\cc\products\_dsh_home\out\ref\<名>\structure.json' 'F:\cc\products\_dsh_home\hf\<项目名>'
```

一次生成：a-roll 铺原片、碎切合并（<0.5s 并入前镜）、**六段骨架**（边界吸附到真实镜头起点、段长 ≥15s）、每镜起头一个角标（`S01 0.00-2.23`，带 `data-layout-allow-overlap`）、每段起点一张段落卡（黑底红条黄字，写 段号/段名/起止秒/镜头数）、字体内置 `assets/fonts/HFSC.ttf`、根节点 `data-no-timeline`（省掉 45 秒轮询）。

改段名不用碰 HTML，改 `segments.json` 的 `names` 再重跑：

```powershell
& 'F:\AI漫剧生产线\工具\py311\python.exe' 'F:\cc\products\_dsh_home\tools\ref_to_project.py' `
    '...\structure.json' '...\<项目名>' --segments segs.json
```

`segs.json` 就是字符串数组：`["开场","讲结构","讲代码","装工具","四种风格","改画幅"]`。段名按内容定（默认名按位置起的，基本都要改）。

### 段名怎么来：先跑 OCR 候选，别硬接 LLM

```powershell
& 'F:\AI漫剧生产线\工具\py311\python.exe' 'F:\cc\products\_dsh_home\tools\segment_label.py' `
    '...\structure.json' '<原片.mp4>' '...\label_candidates.json' '...\segments.json'
```

每段均匀抽 5 帧，用 `rapidocr_onnxruntime`（本机已装）读屏上文字，输出 `candidates`（带 hits/面积/是否字幕）。
然后从候选里挑一个词写进 `segs.json`，再 `--segments` 重跑。

为什么走 OCR 不走模型：调研过 Chapter-Llama（CVPR'25，要微调 Llama + captioner）、ARC-Chapter、dsh-video-localmodel/minuta（要 ollama + qwen3-vl 约 4G）、TextTiling（要 nltk + ASR 文本）、Loups（模板匹配 + OCR）。
结论：这类教程视频的**章节名本来就写在屏幕上**，OCR 一步到位，不需要模型、也不需要 ASR（抖音音视频分流，常常拿不到音轨）。一次 6 段约 40 秒。

OCR 命名四条清洗规则（不加会读出一堆源码）：

1. 过滤我们自己的角标/段落卡文本（`S\d+ x-x`、`x-x·N镜`、右上角两位数字开头的卡）。
2. 含 `<>={}[]|\`` 的判为代码行，丢弃；长度 >16 字判为长句/口播，丢弃。
3. 底部 `sy>0.80` 且字高 <7.5% 画高 → 标 `sub`（字幕），不进最终标题。
4. 同一行水平相邻的大字要合并（竖排/断行的"应用|场景"），否则标题被切碎。

生成后先跑 `hyperframes check .`，0 error 再渲。

### 手动路线（要自己控制版式时）

```powershell
$env:HYPERFRAMES_BROWSER_PATH='C:\Program Files\Google\Chrome\Application\chrome.exe'
cd 'F:\cc\products\_dsh_home\hf'
& '<node>\node.exe' 'node_modules\hyperframes\bin\hyperframes.mjs' init <项目名> -v <参考视频> --skip-transcribe --non-interactive --skip-skills
```

得到 `index.html`：a-roll 视频轨 + 空的可编辑层 + GSAP 时间线，宽高时长已按视频自动对齐。
然后按第一部分的切点把每段写成 clip（文字、色块、字幕条），`data-track-index` 分层。

## 四、渲染与校验

```powershell
& '<node>\node.exe' 'node_modules\hyperframes\bin\hyperframes.mjs' render . -o renders\out.mp4 -q draft -w 1 --fps <原片fps>
```

`-w 1` 比 auto 稳（每个 worker 一个 Chrome，约 256MB）。`--fps` 必须写原片的（本机实测：原片 24fps，不写会按默认 30 渲，帧率对不上）。
校验：ffprobe 看宽高/时长/fps 与原片一致；`measure look` 对比色温差。

## 已知坑

- `reverse start` 是官方付费路径：会先向 HeyGen 记账，Free 账号直接被拦。**不要用它**，拆结构走 `measure` 就够。
- `init -v` 的 whisper 转写默认开，首次会拉模型；先 `--skip-transcribe`，需要字幕再单独转。
- 视频文件名带中文经 URL 编码后进 `src`，能渲染，但改名成英文更省事。
- 官方 `npx skills add heygen-com/hyperframes` 是装给 Claude Code/Codex 的，本机 agent 体系不自动继承；要用就把 SKILL.md 拷进 `.user_skills`。

## 验收三条

1. `structure.json` 的 `shot_count` 与你肉眼看到的镜头数一致（差 1 以内）。
2. 每个 `frames/window-*.jpg` 能看出该段是什么版式（不是全黑/全糊）。
3. 渲染成片宽高、时长与原片对齐，色温差在 ±3 内。
