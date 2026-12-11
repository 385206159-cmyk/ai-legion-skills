---
name: demo-explainer
description: 演示型科普长片的工业化产线（B端知识账号/抖音）。适用于"本地跑大模型、显存够不够、私有化部署、API 对接、外贸独立站、AI 视频运镜、声音降噪、模型评测"这类能当场跑出来的选题；产出 20~45s 横屏样片或 60~90s 长片，含真人钩子+真实数据演示+CTA。内置 12 条结构配方 × 104 套皮肤、素材库（DAM 规范 + 检索）、爆款反拆、分级试错。不适用于纯口播、纯剪辑、宣传片（走 promo-film）、本地实体店实拍（走 local-biz-video）。
---

# 演示型科普片流水线（demo-explainer）

核心判断只有一句：**观众要看的是"你当场跑出来了"，不是"你告诉他结论"。**

对标结论来自 @阿旭Bryson（16.6w）与 @AI导演马丁（43.1w）：他们每条片子都是一个可演示的疑问，
先证伪一个流行做法，再当场给出正确做法，最后用评论关键词换资料。把"讲解"改成"演示"后，
面部/口型/素材搭配的问题一半自动消失——因为画面主体不再是贴片数字人，而是真实运行的现场。

规模上的判断（2026-12 全网调研，见 `references/industry-benchmark.md`）：**大厂不是一个模板，
是一条能养几十套模板的产线**。固定块锁死，变量块随题材换；素材按 DAM 规范入库；爆款反拆成新模板；
模板有寿命指标，跑不动就退役。

## 铁律（违者必被否）

1. **≥60% 画面是真实运行的产物**：命令输出、显存曲线、后台数据、抓包、日志。AI 生成图只能当环境背景，**绝不做能力证据**（素材库里 `evidence=false` 的图不许当数据画面）。
2. **所有数字必须本机实测**（`scripts/probe_vram.py`）。没测的不说，不估、不套模板数。
3. **音轨先行**：旁白定稿并测出时长后才提 H3；改一句就要重出该镜。
4. **人物只在钩子和 CTA 出现**，全画幅、四边羽化，不塞相框/拍立得。
5. **每 3~4 秒必须有一次画面变化**（新行、数字跳、曲线涨、颜色翻），否则观众划走。
6. **片内不放域名/二维码/微信/"看主页"**，只露品牌名；承接一律走评论区关键词。
7. **相邻两条片子不许用同一皮肤**（见 `references/workflows.md`）。
8. **锁死底盘、只暴露旋钮**：段函数、节奏网格、版式是底盘（不改）；`segs.json` + `lines.json` + `brand.json` 是旋钮（只改这些）。要改底盘就新开段函数并登记 `templates/registry.json`。
9. **每画幅一套模板**：16:9 / 9:16 / 1:1 各自一套，不指望自动重排。

## 资产结构（模板矩阵 + 素材库）

```
scripts/      render_skin.py（段函数/皮肤委托） skins.py（104 套） encode_segments.py（编码/拼片/--fast）
              probe_vram.py（真数据） tts_lines.py frames_post.py（混回/锐化/颗粒）
              libgen.py（SDXL 批量出素材） libindex.py（建索引） libsearch.py（检索）
              deconstruct.py（爆款反拆骨架）
references/   spec.md（出片规范） workflows.md（12 条配方） industry-benchmark.md（同行/大厂做法）
templates/    lines.example.json segs.example.json registry.json（模板台账 + 寿命指标）
library/      manifest.json（素材清单） <cat>/*.png（成图） index.json（索引）
workflows/    build_templates.py（12 条节点图 + 校验 + 导出） run_wf.py（跑模板/收产物）
              t01~t12 *.api.json（可直接 POST /prompt） index.json README.md（能力矩阵）
```

- **工作流模板库**（`workflows/`）：12 条按"制作动作"切的节点图，一行命令跑，不用开画布。
  内容配方解决"讲什么"，模板库解决"画面怎么造"。校验器对本机 1594 个节点的真实签名做全量检查，
  枚举值写错直接 FAIL，不会导出一个跑不起来的图。选工具看 `workflows/README.md` 的能力矩阵：
  **画面已有中文只能走 t08（Qwen），中文会被 Flux 改成乱码；换装走 t02 而不是 t08；文字永远 PIL 打。**

- **皮肤**：`skins.list_skins()` 共 104 套 = 12 种底纹（grid/micro/dots/scan/ticks/wave/film/contour/hex/strips/noise/vignette）× 8 组配色 + 8 套语义皮肤。命名 `<pattern>-<palette>`，靠 `EP_SKIN` 切。
- **模板**：`recipe × skin × vN`，登记在 `templates/registry.json`，含 fixed/variable 清单、published 数据、status（active/testing/retired）。
- **素材库**：命名 `<cat>_<主题>_<YYYYMMDD>_<vN>_<aspect>`，元数据四簇（内容/技术/商业/时间）+ `evidence` 布尔 + 层级标签（如 `hw/gpu/vram`）。一张图只进一个主目录，靠标签交叉检索。

## 三步走

### 第一步：选题（能不能当场跑出来）

过不了这一关就换题：

- 有没有一个"大家以为对、其实错"的做法？（先装后算 / 先买卡后测 / 直接上云）
- 我能不能在本机用 3 分钟跑出一个带数字的结果？
- 这个数字能不能打脸那个流行做法？

选题不过关，后面所有工序都是白做。

### 第二步：选模板 + 搭目录

从 `references/workflows.md` 挑一条配方，在 `templates/registry.json` 里找对应的 `recipe × skin`：
优先用 `active` 且和上一条不同的皮肤；没有合适的就新建一条 `testing`（同结构换皮肤 = v(n+1)）。

```
<项目目录>/
  brand.json      可选，品牌包（short/name/accent）——不写就用默认佑心宁容
  lines.json      旁白（id/text/rate）
  segs.json       段表（name/type/fn|person/dur/tts/...）
  assets/         实测截图、定妆照、H3 输入图
  work/           中间产物（vram_probe.csv、tts/、v2/、h3<seg>/）
  成片.mp4
```

### 第三步：出片（分级试错）

```powershell
$env:EP_DIR='<项目目录>'
$env:EP_SKIN='terminal'        # 语义皮肤 或 <pattern>-<palette>

# 0) 分级试错：先用 --fast 只跑钩子（960x540/24fps），5~10s 测方向，别一上来就 1080p 全片
python scripts/encode_segments.py --ep $env:EP_DIR cards --fast --only 0_hook,1_fail

# 1) 采真数据（有真负载就 --cmd，没有就用 SDXL 出图当负载，顺带当素材）
python scripts/probe_vram.py --out $env:EP_DIR\work --cmd "python run.py"

# 2) 旁白（先定稿，再出画）
python scripts/tts_lines.py --ep $env:EP_DIR

# 3) 先看版式（静帧）
python scripts/render_skin.py preview

# 4) 卡片段（终端/曲线/算式/对比）——方向确认后跑全量
python scripts/encode_segments.py --ep $env:EP_DIR cards

# 5) 人物段：H3 出片 → 抽帧 → 超分 → 混回锐化 → 编码
#    出片细节见 skill: h3-digital-human（单镜 ≤5.88s、768²、无音轨、禁写"点头"）
python scripts/frames_post.py blend --raw work\hook_raw --up work\hook_up --out work\h3hook
python scripts/frames_post.py sharp --dir work\h3hook
python scripts/encode_segments.py --ep $env:EP_DIR person

# 6) 拼片
python scripts/encode_segments.py --ep $env:EP_DIR concat --out 成片.mp4
```

素材库：

```powershell
python scripts/libgen.py --lib library            # 按 manifest 批量出图（跳过已存在）
python scripts/libgen.py --lib library --only hw-01 --force
python scripts/libindex.py --lib library          # 扫描 → index.json（尺寸/锐度/evidence）
python scripts/libsearch.py --lib library --tag hw/gpu --json
```

爆款反拆（看到别人跑起来的片子，抄结构不抄内容）：

```powershell
python scripts/deconstruct.py --in 爆款.mp4 --out work\decon_xxx
# → shots/*.jpg（每镜首帧）+ skeleton.md（镜头表/节奏判断/segs 骨架）+ cut_points.json
```

> 注：固定皮肤的片子 scene 分低，脚本会自动降阈值；降到 0.05 还切不碎就说明底版太静态，
> 会退回均匀切 8 段，只供看构图。

## 验收门禁（不过不许交付）

| 项 | 判据 | 怎么查 |
|---|---|---|
| 口型 | 抽 8 帧嘴部，闭/半开/露齿 ≥3 种 | ffmpeg 抽帧拼条，人眼看 |
| 头动 | 每段横移/纵移 ≤6% 脸宽 | `h3-digital-human/scripts/head_motion.py` |
| 音画 | 旁白与音轨互相关峰值 ≥0.9 | `h3-digital-human/scripts/sync_gate.py` |
| 数字一致 | 屏幕数字 = 字幕数字 = 配音说的数字 | 三处逐个对，差 0.1 也算错 |
| 空场 | 任何 3s 窗口内不得只有底图 | 抽帧看 |
| 黑场 | `blackdetect d=0.5:pix_th=0.10` 无判出 | ffmpeg |
| 响亮 | 平均响度 -16~-12 LUFS，峰值 < -1 dB | `volumedetect` |
| 皮肤 | 跟上一条片子不同 | 人工核对 |
| 素材 | 数据画面里的每个图都能在 `library/index.json` 查到时，`evidence` 必须为 true | `libsearch` |

## 踩过的坑（照抄避坑）

1. `R.bg_canvas = bg` 而 `bg()` 内部又调 `R.bg_canvas()` → 无限递归。**先存 `_ORIG = R.bg_canvas` 再替换。**
2. 中文用 `consola.ttf` 渲染 → 全方块。中文一律 `msyh.ttc`/`msyhbd.ttc`，等宽只给数字和命令。
3. H3 会把眨眼冻在某一帧（观众看到"闭眼说话"）。选 `hold` 帧时挑睁眼帧；成段里出现连续闭眼 >0.4s 要重出。
4. 人物 1000² 方块贴上去四边是硬直角，必须四边羽化（左右 90/顶 70/底 160 px），否则一眼贴纸。
5. 显存条上的"93%"其实是警戒线不是当前值，标"警戒"两字，否则观众当成实时占用，和 15.5/16 对不上。
6. 字幕说"15.5G/400兆"、屏幕写"15.4G/606MiB" → 必须统一，配音要一起重录（卡片段录音很便宜，人物段才贵）。
7. 超分后不混回原帧 22% → 皮肤塑料发亮；不加 2~3 的细颗粒 → 一眼 AI。
8. 段内时码要带章节号（01:/02:/03:），不要全片从 00:00 重数。
9. 卡片段第一行别等到 0.4s 才出现，开头空场会被划走。
10. `probe_vram.csv` 缺失时 `render_skin` 会造占位曲线——**占位只许看版式，成片里出现就是假数据**。
11. 固定皮肤 + 元素微动，ffmpeg `scene>0.25` 只能拆出 2 段；反拆要降阈值（脚本已自适应）。

## 迭代机制（每期必做，直到这条流水线足够稳）

- **每期出片后写三行复盘**：这期哪一处被夸了、哪一处被挑刺、下期改哪一条参数。
- 挑刺如果来自"观众/用户直觉"，一律落成规则写进 `references/spec.md` 或本文件坑清单，不只写在聊天里。
- **发布后回填 `templates/registry.json`**：plays / finish_rate / followers；任一较上期下滑 ≥20% → 该模板 `retired`。
- 看到跑量的片子，先 `deconstruct.py` 拆骨架，能复用就新建 `testing` 模板，并补进 `references/workflows.md`。
- 新增题材先在 `references/workflows.md` 里补一条配方（题材/皮肤/段序/必采数据/封面/CTA），再开工。
- 皮肤库每加一套，跑一次 8 套静帧对比，确认没有重复观感。
- 版本记录写在本文件底部。

## 版本

- v1（2026-12-11）：从 002/003 的失败里立规范；落地 terminal 皮肤 + 真数据采集 + 人物四边羽化；
  首次把"讲解型"改成"演示型"；新增 8 套皮肤与 8 条工作流配方。
- v2（2026-12-11）：按同行/大厂调研升级为产线级 —— 皮肤 8 → **104 套**（参数化矩阵），配方 8 → 12 条；
  新增素材库（manifest/libgen/libindex/libsearch，DAM 命名与四簇元数据 + evidence 标记）；
  新增爆款反拆 `deconstruct.py`；编码器加 `--fast/--only` 分级试错；新增品牌包 `brand.json`；
  新增模板台账 `templates/registry.json` 与寿命退役规则；铁律补"锁死底盘/每画幅独立模板"。
