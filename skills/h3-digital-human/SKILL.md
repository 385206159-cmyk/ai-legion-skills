---
name: h3-digital-human
description: 用本地 MiniMax H3（海螺）音画联合模型做「音频驱动口播数字人」成片——一张人物照片 + 一段人声，出口型精准对齐、机位锁死、1080 清晰、音轨用原声的竖版短视频。用户要做数字人口播、AI 主播、门店老板出镜片、虚拟代言人、觉得 MuseTalk/LongCat 嘴动得假或 AI 味重、要批量出门店口播片时使用。
---

# H3 音驱动数字人（本地零积分）

一句话：**照片出画面，人声定口型，音轨不用它，超分补清晰。**

2026-12 在本机（RTX 4070 Ti SUPER 16G）实测跑通，已产出可交付件。这条路线的根因优势在于 H3 是**音画联合 latent**（`Joint video+audio latent`），口型从生成时就跟着音频走，不是"先有画面再补嘴"，所以不存在 MuseTalk 那种"只重绘嘴周像素"的假。

## 什么时候用
- 客户不愿出镜，但可以给一张照片 + 30 秒真声 → 做口播数字人。
- 已有照片 + 已有配音（真人录的或 TTS 的）→ 做门店老板口播、品牌代言片。
- **不要用**这条：全片动作表演、多人对话、镜头运动、需要手势的带货演示。H3 单镜只稳定管"坐着说话"。

## 前置（缺一项就跑不动）
| 项 | 要求 |
|---|---|
| ComfyUI | 服务在 8190（`main.py --listen 127.0.0.1 --port 8190`），`GET /queue` 为空 |
| 显存 | `nvidia-smi` 空闲 ≥ 13G。**只剩 84MB 时单条从 4 分钟拖到 35 分钟** |
| 模型 | `minimax_h3_ref2va_pruned_int8_convrot.safetensors`(19.5G) / `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`(14.6G) / `minimax_h3_video_vae_fp16` / `minimax_h3_audio_vae_fp32` / `minimax_h3_fl2v_turbo_8step...bf16` |
| 超分 | `models/upscale_models/RealESRGAN_x4.pth`（hf-mirror 可下，63.9MB） |
| 工具 | ffmpeg 9.x（**不支持 `-filter_complex_script`**，含中文/空格 filter 走 Python subprocess 列表参数） |

模型目录：`F:\Comfy-Desktop\ComfyUI-Shared\models`。Python 环境用
`F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\.venv\Scripts\python.exe`（torch 2.8.0+cu128），
`standalone-env`、`E:\py311` 都没有 torch。

## 五步

### 1. 备素材
- **照片**：正脸、光线均匀、肩部完整。**必须看清是否方形**——`640×637` 是方形。
- **音频**：真人录最好；TTS 也能用但 AI 味去不掉（见「声音」一节）。先量一遍电平：
  ```powershell
  & 'C:\Tools\ffmpeg\bin\ffprobe.exe' -v error -show_format -show_streams <音频>
  ```

### 2. 生成（方图 768，不铺满竖版）
```powershell
& $py <skill>\scripts\submit_h3.py --image shop_owner.png --audio vo1.mp3 `
    --prompt-file <skill>\prompts\talking_head.txt --seed 771206 --length 90
```
- **尺寸只用 768×768**。1024×1024 实测失败：H3 在第 2 帧自己推镜成大特写。
- **绝不要**把方图塞进 768×1344。`MiniMaxH3ImageToVideo.execute()` 对 first_frame 走
  `_resize(..., "disabled")`，注释原文是 `geometry anchor: plain stretch to canvas` ——
  直接拉伸铺满 = 脸横向压窄 43.1%。
- 提示词必须写死机位：`locked-off static camera, no zoom, no push-in, no dolly`，否则
  H3 自带缓推，5 秒里前 3 秒半身、后 2 秒脸怼镜头。
- `length` 走 `17k+5` 网格：124≈5s、90≈3.75s。音频 3.3 秒配 90 帧刚好。
- 必须接 `CreateVideo`（images=VAEDecode, fps=24）再进 `SaveVideo`。漏了会报
  `video, received_type(IMAGE) mismatch input_type(VIDEO)`。

### 3. 换音轨（关键，别用 H3 输出的声音）
H3 的 audio VAE 会把锚定音频**重建**成 latent 再解码：实测与原声逐样本相关 **r=-0.017**，
波形完全不同，低频变厚、齿音抹平、相位全重算 → 塑料音。
**只取画面，音轨换成原声**，再套去 AI 味链：
```powershell
& $py <skill>\scripts\voice_clean.py --in vo1.mp3 --out vo_clean.wav --mode room
```
链：`highpass=85 → lowpass=12500 → deesser 0.5/0.55/0.55 → acompressor 2.4 → 房间底噪(≈-87dB)+9/19/31ms 早期反射 → 180Hz+1dB、3kHz+1.2dB → loudnorm -16/TP-1.8`。
实测：最静帧从 `0.000000`（-240dBFS）变 `-86.8dB`，RMS 0.059→0.131，峰值 0.79。

**TTS 判定法**（判断声音 AI 味是素材还是后处理的问题）：
静音段样本若精确等于 `0.000000`，就是 TTS —— 真人录音在**任何**设备上都有底噪，
最小值不可能是绝对零。这种情况后处理只能修表面（闷、呲、响度），**改不了韵律**
（重音落点、停顿长度、语速变化），要根治只能换真人录音或做声音克隆。

### 3.5 声音不行就克隆（素材是 TTS 或本人音色不满意时走这步）

只要有 **10～20 秒真人录音**，就能用本地 CosyVoice2 把音色留下来、把韵律换成播音习惯：

```powershell
$tv = 'F:\cc\vp\models\tts_venv\Scripts\python.exe'
& $tv <skill>\scripts\clone_voice_cosy.py --ref 本人.wav --ref-text "参考音原话" `
    --text "要念的文案" --out 配音.m4a --speed 0.92 --dsp
```

- **参考音按整句切**，文字与音频严格对应；9～17 秒最佳。文字对不上会直接影响相似度。
- **不要用 `inference_instruct2`**：这个版本的 instruct2 会把指令（"用低沉磁性的男中音…"）
  当成正文念出来，实测整条 20 秒全是朗读指令。韵律靠 `--speed` + 标点控制。
- **`--dsp`** 是磁性链：胸腔 +2.2dB@130 / 去闷 -1.5dB@430 / 通透 +2dB@3k / 空气 +1.2dB@9k，
  并行压缩 0.55 提密度 + 11/23ms 早期反射。
- 环境硬要求：`tts_venv` 里 **transformers 4.51.3 + tokenizers 0.21.1**。
  装成 5.x 会把 LLM 按 bf16 加载，输出是「河河河」的乱码（听不出字，转写全是幻觉）。
- 实测：音色相似 0.984～0.991（对数谱包络余弦），文案转写 100% 正确，CPU 5～8 秒出 8 秒音频。

### 4. 超分补清晰
768 原生在手机上偏软，1080 要真细节：
```powershell
& $ff -y -i <h3输出>.mp4 -fps_mode passthrough <帧目录>\f_%04d.png
& $py <skill>\scripts\upscale_realesrgan.py --frames <帧目录> --out <超分目录> --final 1080
```
- 纯 torch 复刻 RRDBNet(64/23/32, ×4)，tile 256 + overlap 16，1.5 秒/帧，90 帧 135 秒。
- 锐度（Laplacian 方差）：lanczos 放大 **20.8** → RealESRGAN **97.8**（5 倍）。
- 超分后皮肤会过度平滑、发塑料 → **必须混回原帧 22% 细节 + 细颗粒**，毛孔和发丝才回来。

### 5. 合成竖版 + 出片
```powershell
& $ff -y -framerate 24 -i <超分目录>\f_%04d.png -framerate 24 -i <帧目录>\f_%04d.png -i vo_clean.wav `
  -filter_complex "[1:v]scale=1080:1080:flags=bicubic[pl];[0:v][pl]blend=all_expr='A*0.78+B*0.22',noise=alls=3:allf=t,unsharp=5:5:0.35:5:5:0.0,format=yuv420p[fg];color=c=0x0b0b0d:s=1080x1920[bg];[bg][fg]overlay=0:0:shortest=1[v]" `
  -map "[v]" -map 2:a -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 192k out.mp4
```

## 性能基线（本机实测，8 步 turbo）
| 分辨率 | 每步 | 整条 |
|---|---|---|
| 768×768 | 24s | **224s** |
| 1024×1024 | 49s | 435s（且推镜，弃） |
| 768×1344 | 136s | 2129s（显存被占时） |

方图比竖版快 **9.5 倍**。要出 1 分钟成片就拆成 10 来条短镜分别生成再拼，不要单条长跑。

## 验收口径（数字说话，不算"看着还行"）
1. 比例：主体宽高比与原图差 < 0.01（例：原图 1.0047，产出 1.0062）。
2. 机位：抽 6 帧，人脸框面积波动 < 3%。
3. 口型：抽嘴部特写 8 帧，能数出闭唇/半开/露齿/圆唇 ≥ 4 种形态。
4. 锐度：Laplacian 方差 ≥ 80（1080 颗粒版实测 85～100；裸 768 约 60；lanczos 拉伸只有 21）。
5. 声音：与原声包络相关 r > 0.95 且零滞后；最静帧不为 0。
6. 音轨相关性 ≈ -0.017 的那种必须丢弃（说明用了 H3 输出）。

## 已踩死的坑
- 方图直塞竖版 → 横向压 43%；首次提示词不写锁机位 → 缓推。
- 漏 `CreateVideo` → 400 return type mismatch。
- 1024 方图 → 第 2 帧推镜（不是尺寸问题，是模型行为）。
- 用 H3 音轨 → 声音变塑料 + 韵律仍然是原素材的。
- RealESRGAN 直接出 → 皮肤塑料感，必须混回原细节。
- 显存只剩 84MB 时硬跑 → 模型全量换页，35 分钟一条。
- `ffmpeg -vsync` 在新版已废，用 `-fps_mode passthrough`。

## 与别家路线的差别（别再往回走）
- **闪剪**：真人视频 + 改嘴，需 30～120 秒训练视频，1～6 小时克隆。不做照片驱动。
- **MuseTalk**：照片无下颌数据，只重绘 256×256 面区 → 嘴动得假。
- **LatentSync**：512×512 效果好但需 18GB，16G 跑不动。
- **LongCat**：单图生成整体 AI 味重，且 720p 会触发分页风暴。
- **H3**：音画联合，口型真、无需训练，代价是单条 3 分钟一条 3.7 秒。

## 场景 × 素材 × 剪辑（照片只用一次就会被认出来，必须按场景换）

一条照片只适配一类场景。拿正装书房照去讲火锅店，观众第一眼就出戏。选场景先看手里有什么照片：

| 场景 | 照片要求 | 文案结构 | 片长 | 剪辑手法 |
|---|---|---|---|---|
| **企业/知识讲解** | 正装、书房或办公室、浅景深 | 身份+地域+对象+价值，一句话说完 | 3.5～5s | 人物占上半、下半卖点条（金线+标签+主标+副标+口播字幕+CTA），底部留 200px 避开抖音 UI |
| **门店带货** | 店里实拍、围裙/工作服、背景有烟火气 | 痛点→产品→人证，2～3 句 | 5～8s | 人物口播 + 产品特写插镜 + 价格角标，快切 1.5～2s 一刀 |
| **科普** | 白墙/工作台、干净光线、不要花背景 | 反常识开头 + 3 步解释 | 8～15s | 拆 3～4 段分别生成再拼，每段配一个数字或图示，字幕逐句出 |
| **品牌形象** | 场景空镜 + 人物侧脸，不正面 | 一句主张 | 5s | 慢推（这里才允许运动）+ 字幕居中 + 静音也成立 |

硬规则：
- **单镜 ≤ 5 秒**（H3 网格 90≈3.75s / 107≈4.46s / 124≈5s），长片必须拆镜再拼，不要单条长跑。
- **口播必须配字幕**——多数人静音刷。字幕放画面下三分之一，不放正中。
- **下半黑区不能空着**：素片在抖音上就是"一半黑"，必须叠标题/卖点/CTA（`scripts/pack_overlay.py`）。
- **卖点文字不超过 3 行**，主标 ≤ 6 字。
- 人物区从 y=0 起，文字层从 y≈1150 起，两者不重叠。

## 卖服务怎么用
数字人档：建档费 1980～2980 + 月费 2980～3980。
建档只要客户给「1 张正脸照 + 30 秒真声」，比录视频门槛低得多——这正好解掉
"大部分店主不愿出镜"这个死结。
