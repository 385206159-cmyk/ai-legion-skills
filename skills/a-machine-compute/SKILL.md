---
name: a-machine-compute
description: 把 A 机（DESKTOP-N58VTC3 / 192.168.3.100，RTX 3060 12G）当成第二台 ComfyUI 算力节点用起来——远程投递命令、拉起/重启 ComfyUI、铺模型、提交工作流、取回成片。用户说「A 机」「第二台机器」「把 A 机算力拿过来」「A 机跑一下」「两台机器一起出片」「B 机显存满了挪到 A 机」时使用。
---

# A 机算力节点（第二台 ComfyUI）

一句话：**命令走 `_acmd` 文件队列（必须 `cmd_` 前缀），出片走 HTTP 8188，文件走 SMB。**

A 机是独立 Windows 主机，只有 WLAN 一路可用（`192.168.3.100`，DHCP，会变），没有 SSH、没有 WinRM（本机非管理员配不了 TrustedHosts）。所以**不要**尝试 `Invoke-Command` / `Get-CimInstance -ComputerName`，会直接失败。

## 一、连通性自检（每次开工先跑）

```powershell
# 1) ComfyUI 是否活着
Invoke-RestMethod 'http://192.168.3.100:8188/system_stats' | Select-Object -Expand devices
# 2) 共享是否可读
Test-Path '\\192.168.3.100\F$\_acmd\out\_heartbeat_A_LOCAL.txt'
# 3) 心跳是否新鲜（执行器每 2 分钟写一次）
Get-Content '\\192.168.3.100\F$\_acmd\out\_heartbeat_A_LOCAL.txt'
```

心跳超过 5 分钟没更新 = 计划任务 `A_B2A_Executor` 停了，先投一个 `cmd_probe_*.ps1` 试探，仍无回执再考虑 RDP。

## 二、远程执行协议（唯一通道）

- **投递**：把 `.ps1` 写到 `\\192.168.3.100\F$\_acmd\in\`，**文件名必须以 `cmd_` 开头**（执行器只扫这个前缀）。日期开头的脚本会一直堆在 `in` 里不执行，这是历史上"找不到执行器"的根因。
- **执行者**：计划任务 `A_B2A_Executor`，每分钟以 SYSTEM 跑 `F:\llmsrv\products\_a_executor.ps1`，单实例，靠 `F:\_acmd\_executor.lock` 加锁（age > 5 分钟视为僵死可清）。
- **取回执**：`\\192.168.3.100\F$\_acmd\out\DESKTOP-N58VTC3_<脚本名去掉 cmd_ 与后缀>.log`，同时脚本会被移进 `done\`。
- **铁律**：脚本里**禁止**写超过 30 秒的 HTTP 等待（`Invoke-WebRequest -TimeoutSec 75` 这类会把单实例执行器拖死并留下锁，后续投递全部停摆）。等待拆到 B 机侧做。

最小模板：

```powershell
$ErrorActionPreference = "Continue"
"hello $(Get-Date -Format s)" | Set-Content 'F:\_acmd\out\my_result.log' -Encoding UTF8
```

## 三、ComfyUI 生命周期

```powershell
# 启动（SYSTEM 会话默认 GBK，必须带 UTF-8 环境变量，否则 custom node 告警含非 GBK 字符时 UnicodeEncodeError 直接崩）
# 启动脚本已固化在 F:\_acmd\comfy_boot.bat
$env:PYTHONUTF8 = "1"; $env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUNBUFFERED = "1"
Start-Process -FilePath 'F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\.venv\Scripts\python.exe' `
  -ArgumentList 'main.py','--listen','0.0.0.0','--port','8188','--enable-cors-header' `
  -WorkingDirectory 'F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI' -WindowStyle Hidden
```

- 开机自启：计划任务 `A_ComfyUI`（onstart / SYSTEM / HIGHEST，跑 `F:\_acmd\comfy_boot.bat`）。
- **不要**用 `Start-Process` + `cmd /c "set PYTHONUTF8=1 && ..."`：`set X=1 &&` 会被当成非法值，报 `preconfig_init_utf8_mode`。
- 新增模型文件后，`folder_paths` 的目录 mtime 变化会自动重扫；实测拷完 wav2vec2 无需重启即可被 `object_info` 列出。若未列出再重启。

## 四、模型现状（2026-12-07 实测）

目录：`F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\models`

| 类别 | 文件 | 大小 | 用途 |
|---|---|---|---|
| diffusion_models | `LongCat-Avatar-Single_comfy-Q3_K_M.gguf` | 9.19G | **不可用**（实测崩成彩色噪点，见第七节第 10 条） |
| diffusion_models | `LongCat-Avatar-single_fp8_e4m3fn_scaled_mixed_KJ.safetensors` | 15.74G | **唯一可用**的 LongCat 权重（fp8 scaled，质量接近 bf16） |
| loras | `LongCat\LongCat_distill_lora_rank128_bf16.safetensors` | 2.35G | 蒸馏 LoRA，strength 0.9 |
| text_encoders | `umt5-xxl-enc-fp8_e4m3fn.safetensors` | 6.27G | LongCat/Wan 的文本编码器 |
| vae | `Wan2_1_VAE_bf16.safetensors` | 0.24G | Wan2.1 VAE |
| wav2vec2 | `wav2vec2-chinese-base_fp16.safetensors` | 0.18G | **LongCat 音频驱动，中文音素** |
| upscale_models | `RealESRGAN_x4plus.pth` | — | 超分 |

**没有**：Wan2.1 主模型（14B/5B）、SDXL/Flux 权重（`F:\models\FLUX.2-klein-4B` 是 `.incomplete` 残件）、whisper。→ A 机目前**只能跑 LongCat-Avatar 一条视频线**，不要指望它出 Wan I2V 或文生图。

音频编码器的选择（关键，别走错）：

- **走 wav2vec2**：`Wav2VecModelLoader` + `MultiTalkWav2VecEmbeds`，中文用 `wav2vec2-chinese-base_fp16`。官方 `LongCatAvatar_audio_image_to_video_example_01.json` 就是这条，已跑通。
- **不要走 whisper**：`LongCatAvatarWhisperEmbeds` + `WhisperModelLoader` 要求 `models/audio_encoders` 里有 Whisper-large-v3 的 **transformers state_dict**（键名 `model.*`，`openai/whisper-large-v3` 的 `model.safetensors` 约 3.09GB）。A 机该目录不存在，B 机只有 wav2vec2。**除非另有需求，不要为它下载 3GB**。

## 五、LongCat 单窗口出片（可直接提交的 API 工作流）

工作流 JSON：`F:\cc\products\a_machine_bridge\wf_longcat_a_single.json`（15 节点，480×832 竖版，93 帧 ≈ 5.8s）。

关键参数（照抄，别改）：

| 节点 | 参数 | 值 |
|---|---|---|
| ImageResizeKJv2 | width/height/keep_proportion/divisible_by | 480 / 832 / crop / 16 |
| WanVideoVAELoader | model_name / precision | `Wan2_1_VAE_bf16.safetensors` / bf16 |
| WanVideoTextEncodeCached | model_name / precision / quantization | `umt5-xxl-enc-fp8_e4m3fn.safetensors` / bf16 / fp8_e4m3fn |
| WanVideoBlockSwap | blocks_to_swap / prefetch_blocks | 25 / 1（48 块模型） |
| WanVideoLoraSelect | lora / strength / merge_loras | `LongCat\LongCat_distill_lora_rank128_bf16.safetensors` / 0.9 / **false**（GGUF 强制关） |
| WanVideoModelLoader | model / base_precision / quantization / load_device | `LongCat-Avatar-single_fp8_e4m3fn_scaled_mixed_KJ.safetensors` / **bf16** / **fp8_e4m3fn_scaled** / offload_device |
| Wav2VecModelLoader | model / base_precision | `wav2vec2-chinese-base_fp16.safetensors` / fp16 |
| TrimAudioDuration | start_index / duration | 0.0 / 窗口秒数（如 3.5） |
| MultiTalkWav2VecEmbeds | num_frames / fps / audio_scale / audio_cfg_scale / multi_audio_type | **1000（不是窗口帧数！）** / **32** / 1.0 / 2.0 / para |
| WanVideoLongCatAvatarExtendEmbeds | num_frames / overlap / frames_processed / if_not_enough_audio / ref_frame_index / ref_mask_frame_range | 93 / 1（首窗） / 0 / pad_with_start / 10 / 3 |
| WanVideoSchedulerv2 | scheduler / steps / shift | `longcat_distill_euler` / 12 / 12.0 |
| WanVideoSamplerv2 | cfg / seed / force_offload | 1.0 / 自定义 / true |
| VHS_VideoCombine | frame_rate / format | **16** / video/h264-mp4 |

**fps 语义**：wav2vec2 侧按 `fps=32` 取特征，模型 audio stride 2，所以输出视频是 **16fps**。两个数不能写成一样。

提交与取片：

```powershell
& 'F:\AI漫剧生产线\工具\py311\python.exe' -X utf8 build_longcat_single.py --submit
# 输出落在 A 机 output\LongCatA_verify_00001.mp4（SMB 直接读）
```

续写长片：不重建图，直接用官方多窗口示例 `custom_nodes\ComfyUI-WanVideoWrapper\example_workflows\LongCatAvatar_audio_image_to_video_example_01.json`（100 节点，3 窗口），把 `WanVideoLongCatAvatarExtendEmbeds.overlap` 设 13、`frames_processed` 逐窗 +93。

## 六、性能与显存（实测口径，2026-12-07）

| 配置 | 耗时 | 结果 |
|---|---|---|
| 480×832 / 93 帧 / 12 步 / **Q3_K_M** / swap 25 | 50 分钟 | **崩**：首帧正常，第 2 帧起全灰噪 |
| 240×416 / 49 帧 / 12 步 / **Q3_K_M** / swap 25 | 6.5 分钟 | **崩**：彩色噪点 |
| 240×416 / 49 帧 / 12 步 / **fp8_scaled** / swap 25 | 7.0 分钟 | **通过**：人物一致、口型有变化、机位稳定 |
| 480×832 / 49 帧 / 12 步 / fp8_scaled / swap 25 | 见下方实测 | 正式分辨率基线 |

运行期特征（A 机抓拍）：GPU 利用率 100%、显存 10.8/12.3G、温度 65℃；显存会在 3.2–5.7G 空闲之间波动（block swap 换页正常现象，不是异常）。

结论：**A 机适合当"过夜/排队机"批量出货，不适合要求 10 分钟内出片的交互场景。** B 机（4070 Ti SUPER 16G）才是主力。分辨率对耗时近似线性×4（面积），帧数线性。

## 七、坑清单（全部实测踩过）

1. `cmd_` 前缀漏了 → 脚本永久躺在 `in\` 不执行。
2. 脚本里 75–120 秒的 `Invoke-WebRequest` → 单实例执行器被拖住，留下 `_executor.lock`，后续投递全停。删锁 + 缩等待。
3. `Start-Process` + `set PYTHONUTF8=1 &&` → `preconfig_init_utf8_mode` 报错。用 `$env:` 再 `Start-Process`。
4. 无 UTF-8 环境变量 → custom node 告警含非 GBK 字符时进程直接崩，8188 起不来。
5. 手工往 `C:\Windows\System32\Tasks` 写 XML 冒充计划任务 → 任务服务不采纳，必须有 `schtasks /create` 在本地执行。
6. `WanVideoModelLoader` 的 `merge_loras` 对 GGUF / scaled fp8 必须 false。
7. LongCat 只支持 **bf16** base_precision（官方 Note），fp16/fp32 会崩；sageattention 1.0.6 不兼容，用 `sdpa`。
8. 12GB 卡跑 LongCat 必须 block swap；`blocks_to_swap` 25 是 48 块模型的安全值，往下调会 OOM。
9. A 机 IP 是 DHCP，重启后可能变；每次先 `Test-Path` 共享再干活。
10. **Q3_K_M GGUF 直接出噪点**（最贵的一课）：第 1 帧因为是 ref latent 直接解码所以正常，第 2 帧起模型生成的部分全是灰噪/彩噪。换 fp8_scaled 立刻正常。视频扩散模型不要用 3bit 量化——省下的 6.5G 换来 50 分钟废片。
11. `MultiTalkWav2VecEmbeds.num_frames` 必须填大值（官方示例 1000），**不能填窗口帧数**。它是"编码多少音频特征"，ExtendEmbeds 再按 `frames_processed` 切片；填 93 会让后半段没音频条件，表现为崩或嘴不动。
12. `fps=32`（输入侧）与输出 `frame_rate=16` 是两个数：模型 audio stride 2，写成一样会导致口型速度错一倍。

## 八、验收线

- 队列清空、`output\*.mp4` 存在且 > 100KB；
- 视频 `ffprobe` 帧数 = 93、fps = 16、分辨率 480×832；
- 抽 8 帧看口型：能数出闭唇/半开/露齿/圆唇 ≥ 4 种形态（否则音频没驱动上）；
- 音轨用**原声**（LongCat 输出的音轨是重建的，会塑料），`ffmpeg` 换回 `TrimAudioDuration` 那条。

## 九、停止条件

- ComfyUI 起不来且连续 2 次重启失败 → 停，改 RDP 人工排查，不要无限投递。
- 单条超过 60 分钟 → 中断（`POST /interrupt`），降帧数或换 B 机，不要硬等。
- 显存打满 + GPU 掉到 0% 且持续 3 分钟 → 判定换页风暴，中断并减 `blocks_to_swap` 以外的参数（分辨率/帧数）。
