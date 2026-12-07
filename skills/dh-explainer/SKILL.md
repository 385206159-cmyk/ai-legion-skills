# dh-explainer · 数字人讲解版成片流水线

把一条**已经剪好、但没有口播人声**的成片，升级成「数字人开口讲解 → 缩成圆形小窗 → 主片继续走」的讲解版。
版式手法来自抖音常见的「AI 讲解」类视频：开头人物占满屏幕讲主张，之后人物缩到角落当小窗常驻，主内容继续走。

## 什么时候用

- 手里有一条 20–60s 的商品/门店/公司介绍片，画面已经剪好，只是**没有解说声音**。
- 要求加「数字人出镜讲解」「口播 + 画中画」「开场真人、后面小窗陪讲」。
- 需要一条能复跑的流水线，而不是每次手搓 ffmpeg 与 Remotion。

不适用：需要真人实拍；纯图文视频（没有主片可垫）；需要 3D 数字人全身/多机位（本流水线只做头肩口播 + 2D 版式）。

## 输入

1. **主片**：16:9 横版 mp4（本模板按 1920×1080 设计），带节奏床与音效、无口播。这是唯一不能缺的素材。
2. **口播文案**：8–12 句短句，每句 3–5 秒。总口播时长必须 ≤ 主片时长（模板默认 30s）。
3. **锚图风格**：人物长相/服装/场景写进 `anchor_prompt`。想换成真人形象，就把用户正脸照裁成 768 方图直接当锚图（跳过 anchor 阶段，把 `anchor_file` 指到它）。
4. **主张卡三行字**：`kicker`（上方小标）、`title_l1/title_l2`（两行大字）、`sub`（副行）。

## 输出

- 成片：`out/<out>`，1920×1080 / 24fps / h264 + aac 48k 立体声，响度 −15 LUFS、真峰 ≥ −1.8 dBFS。
- 中间件：`audio/vo/vo_clean.wav`（去 AI 味人声）、`digital/clip_XX.mp4`（数字人片段）、`out/picture.mp4`（无声画面）、`audio/mix.wav`（终轨）。
- 抽帧：`out/qc/f_*.png`，用于人工过一眼版式与口型。

## 一条命令

```powershell
python tools/dh-explainer/scripts/dh_pipeline.py film.json --stage all
```

单跑某段（改文案后不必重跑数字人）：

```powershell
python ...\dh_pipeline.py film.json --stage vo        # 只重做配音与时间轴
python ...\dh_pipeline.py film.json --stage clips --only 3,4
python ...\dh_pipeline.py film.json --stage mix
```

阶段与依赖：

| 阶段 | 做什么 | 依赖 |
|---|---|---|
| `vo` | edge-tts 逐句合成 → 单句 wav + `timeline.json` + 整轨 | edge-tts 可 import |
| `clean` | 去 AI 味（highpass/去齿音/压缩/底噪/早期反射） | `h3-digital-human/scripts/voice_clean.py` |
| `anchor` | ComfyUI 出 768 方图锚图 | 本地 ComfyUI（`/prompt` `/history`） |
| `clips` | 逐句 H3 数字人片段（**全片同 seed**） | ComfyUI + `submit_h3.py` + GPU ≥13G |
| `hd` | 指定片段超分 1080 并混回 22% 原细节 | `upscale_realesrgan.py` |
| `copy` | 片段进 `public/dh/`，主片拷成 `public/base.mp4` | — |
| `ts` | 按 `timeline.json` 生成 `DhExplain.tsx`（SEGS 帧号自动算） | — |
| `mix` | 主片音轨 0.30 + 人声 → loudnorm −15 | ffmpeg |
| `render` | Remotion 渲染无声画面 | node/npx + Remotion 工程 |
| `mux` | 画面 + 混音 → 成片 | ffmpeg |
| `qc` | 时长/帧数/响度/真峰/**语音频带相关** | numpy |

## film.json（最小可用）

```json
{
  "root": "<项目根绝对路径>",
  "ffmpeg": "C:\\Tools\\ffmpeg\\bin\\ffmpeg.exe",
  "ffprobe": "C:\\Tools\\ffmpeg\\bin\\ffprobe.exe",
  "py": "<带 edge_tts / numpy 的 python.exe>",
  "h3_skill": "F:\\cc\\products\\ai-legion-skills\\skills\\h3-digital-human",
  "comfy": "http://127.0.0.1:8190",
  "comfy_input": "<ComfyUI input 目录>",
  "comfy_output": "<ComfyUI output 目录>",
  "fps": 24,
  "total_sec": 30,
  "voice": "zh-CN-YunjianNeural",
  "rate": "+2%",
  "pitch": "-3Hz",
  "lines": ["…8 句…"],
  "line_keys": ["每句要高亮的关键词"],
  "base": "out/<主片>.mp4",
  "anchor_prompt": "…768 方图头肩…",
  "anchor_negative": "…",
  "ckpt": "RealVisXL_V4.0.fixed.safetensors",
  "anchor_prefix": "anchor/<name>",
  "anchor_file": "<name>_00001_.png",
  "anchor_file_in": "<name>.png",
  "seed": 771206,
  "h3_prompt": "…锁机位 + 白衬衫 + 讲话…",
  "hd_clips": [1, 2],
  "intro_seg": 2,
  "comp": "YouxinPromoV2",
  "remotion_project": "video",
  "template": "<skill>/templates/DhExplain.tsx.tpl",
  "ts_out": "video/src/film/DhExplain.tsx",
  "public_base": "video/public/base30.mp4",
  "kicker": "…", "title_l1": "…", "title_l2": "…", "sub": "…",
  "pip_d": 256, "bed_gain": 0.30,
  "out": "out/<成片>.mp4"
}
```

`intro_seg` = 开头几句用全屏（默认 2 句 ≈ 7.5s），第 3 句起进 PIP。

## 版式尺寸（模板内可调）

- 全屏：人物 1080 方图贴右（left 742 / top 0），背景是同一段放大 46px 高斯 + brightness 0.30，左侧全幅暗渐变压到 0.97 起。
- PIP：直径 `pip_d`（默认 256），左下 margin 72；圆内视频窗口 = 1.375×D，偏移 −0.1875D / −0.039D，即露出原帧 73%，头肩完整、不切发顶。
- 字幕：底部 42，54px 衬线，白字强阴影，关键词青色 `#35D0E0`；底部长 240px 可读性渐变。

改竖版 9:16 时：画布改 1080×1920，PIP 仍左下但 `pip_d` 提到 300，字幕宽限缩到 900，主片用 `objectFit: cover` 会裁两侧——先确认主片能承受裁切再上竖版。

## 验收口径（qc 阶段机检，全过才算交付）

1. 时长 = 主片时长 ±0.05s；帧数 = 时长 × fps。
2. **语音频带（300–3000Hz）包络相关 r ≥ 0.90**。这一条是人声是否真进片的唯一硬证据：只看总 RMS 会被节奏床骗过（背景乐一响，RMS 就"有声音"）。
3. 响度 −17…−14 LUFS；真峰 ≤ −1.0 dBFS。
4. 抽帧里开口帧口型与文案对得上；PIP 段头肩不切；开场无底层旧字幕透出。

## 死坑清单（每条都真踩过）

1. **sidechaincompress 会把人声整轨吞掉**：把同一路 `[vo]` 同时接 main 与 sidechain，输出只剩被压过的底乐，实测成片与配音相关 r = −0.04，人耳却是"有背景音乐"。正确做法：底乐固定 `volume=0.30`，人声单独进 `amix`。
2. **H3 会重绘锚图的脸**：不同 seed 出的 8 条不是同一张脸。全片统一一个 seed（本片 771206），跨镜才稳。
3. **H3 的音频是塑料音**：audio VAE 重建后与原声相关 r ≈ −0.02，必须整体丢弃，只用画面 + edge-tts 配音。
4. **开场淡出会露出底层主片自己的旧字幕**：旧片的痛点三条会透进来。开场结束要**硬切**，不能 fade。
5. **帧率不对会重采样抖动**：H3 原生 24fps，版式也做 24fps；主片若是 30fps，Remotion 会自动重采样，别再套 `-vsync`（ffmpeg 9.x 已废，用 `-fps_mode passthrough`）。
6. **RealVisXL_V4.0.safetensors 可能是 0 字节坏文件**：报 `safetensors header is incomplete` 时换 `RealVisXL_V4.0.fixed.safetensors`。
7. **锚图必须 768 方图**：1024 方图 H3 会自己推镜；768 直塞 16:9 会横向压 43%，必须"贴右 + 左渐变"而不是拉伸。
8. **口播超长**：8 句 rate −4% 时总长 35.7s > 30s。先砍字，再 `+2%`；单句超过网格上限（5s=124 帧）要拆句，不能硬塞。
9. **数字人禁 tmix**：会出双嘴。超分只做空间域。
10. **PowerShell 里 `Start-Process -ArgumentList '--x='+$v`** 会被当嵌套数组报错；先建数组再传。

## 复用提示

- 只改文案：`--stage vo,clean,mix,ts,render,mux,qc`，数字人片段可复用（但帧数变了口型会对不上，改了句子就重跑对应 `clips`）。
- 换人：改 `anchor_prompt` 重跑 `anchor` + `clips`；想要本人出镜就用本人 768 方图当 `anchor_file_in`。
- 换音色：`voice` 改 `zh-CN-YunxiNeural`/`zh-CN-XiaoxiaoNeural` 等，rate 一并压回 ≤ 主片时长。
