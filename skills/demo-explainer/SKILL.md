---
name: demo-explainer
description: 演示型科普长片的出片流水线（B端知识账号/抖音）。适用于"本地跑大模型、显存够不够、私有化部署、API 对接、外贸独立站、AI 视频运镜、声音降噪、模型评测"这类能当场跑出来的选题；产出 20~45s 横屏样片或 60~90s 长片，含真人钩子+真实数据演示+CTA。不适用于纯口播、纯剪辑、宣传片（走 promo-film）、本地实体店实拍（走 local-biz-video）。
---

# 演示型科普片流水线（demo-explainer）

核心判断只有一句：**观众要看的是"你当场跑出来了"，不是"你告诉他结论"。**

对标结论来自 @阿旭Bryson（16.6w）与 @AI导演马丁（43.1w）：他们每条片子都是一个可演示的疑问，
先证伪一个流行做法，再当场给出正确做法，最后用评论关键词换资料。我们把"讲解"改成"演示"后，
面部/口型/素材搭配的问题一半自动消失——因为画面主体不再是贴片数字人，而是真实运行的现场。

## 铁律（违者必被否）

1. **≥60% 画面是真实运行的产物**：命令输出、显存曲线、后台数据、抓包、日志。AI 生成图只能当环境背景，**绝不做能力证据**。
2. **所有数字必须本机实测**（`scripts/probe_vram.py`）。没测的不说，不估、不套模板数。
3. **音轨先行**：旁白定稿并测出时长后才提 H3；改一句就要重出该镜。
4. **人物只在钩子和 CTA 出现**，全画幅、四边羽化，不塞相框/拍立得。
5. **每 3~4 秒必须有一次画面变化**（新行、数字跳、曲线涨、颜色翻），否则观众划走。
6. **片内不放域名/二维码/微信/"看主页"**，只露品牌名；承接一律走评论区关键词。
7. **相邻两条片子不许用同一皮肤**（见 `references/workflows.md`）。

## 三步走

### 第一步：选题（能不能当场跑出来）

过不了这一关就换题：

- 有没有一个"大家以为对、其实错"的做法？（先装后算 / 先买卡后测 / 直接上云）
- 我能不能在本机用 3 分钟跑出一个带数字的结果？
- 这个数字能不能打脸那个流行做法？

选题不过关，后面所有工序都是白做。

### 第二步：选工作流 + 搭目录

从 `references/workflows.md` 挑一条（八条配方：硬件/架构/开发/数据/AI视频/声音/评测/外贸），
按配方确定：皮肤、段序、必须采集的真数据、封面句式、CTA 关键词。

项目目录约定：

```
<项目目录>/
  lines.json      旁白（id/text/rate）
  segs.json       段表（name/type/fn|person/dur/tts/...）
  assets/         实测截图、定妆照、H3 输入图
  work/           中间产物（vram_probe.csv、tts/、v2/、h3<seg>/）
  成片.mp4
```

### 第三步：出片

```powershell
$env:EP_DIR='<项目目录>'
$env:EP_SKIN='terminal'        # 按配方选：terminal/blueprint/dashboard/code/film/studio/lab/nightmap

# 1) 采真数据（有真负载就 --cmd，没有就用 SDXL 出图当负载，顺带当素材）
python scripts/probe_vram.py --out $env:EP_DIR\work --cmd "python run.py"

# 2) 旁白（先定稿，再出画）
python scripts/tts_lines.py --ep $env:EP_DIR

# 3) 先看版式（静帧）
python scripts/render_skin.py preview

# 4) 卡片段（终端/曲线/算式/对比）
python scripts/encode_segments.py --ep $env:EP_DIR cards

# 5) 人物段：H3 出片 → 抽帧 → 超分 → 混回锐化 → 编码
#    出片细节见 skill: h3-digital-human（单镜 ≤5.88s、768²、无音轨、禁写"点头"）
python scripts/frames_post.py blend --raw work\hook_raw --up work\hook_up --out work\h3hook
python scripts/frames_post.py sharp --dir work\h3hook
python scripts/encode_segments.py --ep $env:EP_DIR person

# 6) 拼片
python scripts/encode_segments.py --ep $env:EP_DIR concat --out 成片.mp4
```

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

## 迭代机制（每期必做，直到这条流水线足够稳）

- **每期出片后写三行复盘**：这期哪一处被夸了、哪一处被挑刺、下期改哪一条参数。
- 挑刺如果来自"观众/用户直觉"，一律落成规则写进 `references/spec.md` 或本文件坑清单，不只写在聊天里。
- 新增题材先在 `references/workflows.md` 里补一条配方（题材/皮肤/段序/必采数据/封面/CTA），再开工。
- 皮肤库每加一套，跑一次 8 套静帧对比，确认没有重复观感。
- 版本记录写在本文件底部。

## 版本

- v1（2026-12-11）：从 002/003 的失败里立规范；落地 terminal 皮肤 + 真数据采集 + 人物四边羽化；
  首次把"讲解型"改成"演示型"；新增 8 套皮肤与 8 条工作流配方。
