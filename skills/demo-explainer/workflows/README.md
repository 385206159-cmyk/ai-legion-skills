# workflows —— ComfyUI 工作流模板库

12 条**可提交执行**的节点图（API 格式 JSON），每条都能用一行命令跑，不用开画布。
这是 demo-explainer 的"制作动作层"：内容配方（references/workflows.md 的 12 条）解决"这条片子讲什么"，
模板库解决"这一期的画面怎么造出来"。

## 快速用法

```powershell
cd F:\cc\products\ai-legion-skills\skills\demo-explainer\workflows
$py = 'E:\py311\python.exe'

& $py build_templates.py --check     # 对本机 /object_info 校验全部节点、连线、枚举值
& $py build_templates.py --export    # 校验通过后写 *.api.json + index.json

& $py run_wf.py t01_sdxl_t2i --set prompt="机房特写，冷蓝指示灯" --out .\out
& $py run_wf.py t03_img_upscale --set image=D:\pics\a.png --out .\out
& $py run_wf.py t08_qwen_edit --fit --set image=D:\pics\frame.png --set prompt="..." --out .\out
```

`run_wf.py` 会：把本地素材自动拷进 ComfyUI input → 提交 `/prompt` → 轮询 `/history` →
打印产物路径 → `--out` 时把产物收过来。`--dry` 只打印最终 prompt 不提交。

## 12 条清单

| id | 用途 | 档位 | 实测 |
|---|---|---|---|
| t01_sdxl_t2i | 文生图（素材/背景板） | verified | 768²/12 步 15s |
| t02_sdxl_i2i | 图生图（同风格变体、保脸） | runnable | 未单独出样 |
| t03_img_upscale | 图像超分 x4 | verified | 768→3072 15s |
| t04_birefnet_matte | 抠图出 RGBA | verified | 768 RGBA 15s |
| t05_h3_lipsync_shot | H3 音驱动数字人口播 | verified | 003 期主力，已在用 |
| t06_wan_flf | Wan 首尾帧（转场） | runnable | 待出样 |
| t07_wan_i2v | Wan 图生视频（B-roll） | runnable | 见下方踩坑 |
| t08_qwen_edit | Qwen 指令改图 | runnable | 135s，见能力矩阵 |
| t09_flux_kontext | Flux Kontext 改图 | runnable | 180s，见能力矩阵 |
| t10_vhs_extract | 视频抽帧 | verified | — |
| t11_vhs_reencode | 重封装/合音 | verified | — |
| t12_sdxl_t2i_hd | 文生图+超分一条龙 | runnable | 768→3072 30s |

档位含义：`verified` = 本机实跑出过产物；`runnable` = 节点与枚举全部校验通过、参数已核实，但未逐条出样。

## 实测出来的能力矩阵（选工具就看这张表）

同一张 003 钩子帧（1920×1080，画面里有多行中文关键词）分别喂给两条编辑线：

| 能力 | Qwen-Image-Edit (t08) | Flux Kontext (t09) |
|---|---|---|
| 保住画面里的中文文字 | **★★★★★ 几乎逐字保留** | ★★ 变乱码（实测出现"骈54唷能3人呜"） |
| 保版式/比例 | ★★★★（必须配 `--fit`） | ★★★★（自带 `FluxKontextImageScale`） |
| 改背景/删物件 | ★★★★ | ★★★★ |
| 换衣服 | ★★ **不生效**（只改质感不换款） | ★★★ |
| 人脸保持 | ★★ 会磨皮发塑料 | ★★★ |
| 单张耗时（首次） | ~135s | ~180s |

结论：
1. **画面里已经有中文，只用 t08，绝不用 t09**；t09 只用于无字画面。
2. **要换装/换造型，用 t02（图生图，denoise 0.55）比 t08 更可靠**；t08 只适合改背景和删东西。
3. 任何情况下**文字都不要交给生成模型**，一律 PIL/字体事后叠——这条已被两次实测验证。

## 踩过的坑（照抄别改）

- **中文 prompt 必须写成 `--set prompt=@prompts/xxx.txt`**。Windows PowerShell 5.1 把中文 argv
  按 ANSI 代码页传给 python，中文会变成问号/乱码，模型等于收到空 prompt——
  实测表现为"要机房特写，出来一张礼服人像"（RealVisXL 空 prompt 的默认倾向）。
  `run_wf.py` 现在支持 `@文件` 读 UTF-8 值，并在提交后回显真正进模型的 prompt，别再直接塞中文。
- `LoadWanVideoT5TextEncoder` **不接受 fp8 scaled 的 T5**，必须 `umt5_xxl_bf16_fixed.safetensors`，
  给 `fp8_e4m3fn_scaled` 会直接 `ValueError: fp8 scaled is not supported by this node`。
- **Wan 14B + bf16 T5 在 16G 卡上会长时间 swap**：实测 49 帧 480p 跑到 40 分钟仍未出片
  （GPU 99%、显存 15862/16376，不是 OOM 而是抖动），且**单队列会把后面所有任务堵死**。
  要跑 Wan 就单独排期、先把队列清空，别和图像任务混着用。
- 编辑类模板（t08）**必须 `--fit`**，否则固定 1024² 会把竖版或宽版画面裁/重排成方图。
- H3 系列（t05）尺寸锁死 768²，`--fit` 已做保护：模板 params 里没声明 width 的不会被改。
- 校验器是对本机 1594 个节点的真实签名做的，枚举值写错会直接 FAIL，不会导出一个跑不起来的图。
- `object_info.json` 带 UTF-8 BOM，Python 读必须 `encoding="utf-8-sig"`。


## 加新模板的流程

1. 先在 `build_templates.py` 的 `TEMPLATES` 里加一条，节点 id 用字符串，连线写 `["$id", slot]`，参数位写 `"@名字"`；
2. `--check`，按报错改枚举值和输入名（校验会告诉你哪一行不合法）；
3. `--export`；
4. `run_wf.py <id> --dry` 看最终图，再实跑一次，把真实耗时和能力边界回填到 `use` 字段和本文件的能力矩阵；
5. 只有跑出过产物的才允许标 `verified`。
