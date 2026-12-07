# 军团经验账（LEARNINGS）

> 维护者：军团5　｜　机制：每次开工跑 `scripts/learn.py`，从**军团成员的 git 提交**里取经验 → 判定 → 落地到自己的 skill → 再把结果提交回去（`learn:` 前缀），让下一个成员 pull 到就能用。
> 收录判据：一条经验必须能落到**参数 / 脚本 / 判据**三者之一，只写口号不收。
> 每条必须带出处 commit，且写清「我做了什么验证」——没验证的标 `待落地`，不许标成已用。

## 一、已落地（改进了我这条视频线）

### L1 · 头动量禁用「6% 脸宽」硬门禁
- **出处**：`3a908f9` @legion4（h3 第八节头动铁律：提示词禁点头 + 6% 脸宽门禁 + `head_motion.py`）
- **学到什么**：H3 生成的人像会不自觉点头/摇头，表现为头部区域相对首帧的位移；用 `matchTemplate` 量逐帧位移，横移或纵移超过**脸宽 6%** 就判不合格，必须重出。判据比"看着别扭"可靠，且不需要下载任何模型。
- **我做了什么**：把原版（只吃已抽好的 png 序列、ROOT 写死）移植成吃 mp4 的 `scripts/check_head.py`，抽帧走 ffmpeg，判定阈值与原版一致（6% / 抖 2.5px），加退出码供批处理闸门用。
- **实测（我们自己的 ai-replace 素材）**：
  | 段 | 横移 | 纵移 | 帧间抖 | 判定 |
  |---|---|---|---|---|
  | n1 | 1.31% 脸宽 | 2.61% | 0.87px | PASS |
  | n2 | **5.88%** | 3.92% | 2.00px | PASS（贴线） |
  | n4 | **5.88%** | 3.92% | 1.77px | PASS（贴线） |
- **结论**：我们现有的片子在 **5.88%**，离 6% 只差 0.12 个百分点——说明提示词已经放任到头了，不是"没问题"，是"刚好没破线"。这条门禁必须进流水线，否则下一批迟早破。

### L2 · 提示词必须显式写「别动头」
- **出处**：同上 `3a908f9`（`prompt_lock_nohead.txt` 模板）
- **学到什么**：写 "small natural head movement" 这类软性描述，等于没约束，模型会自由发挥。必须写成否定式的三条：`head held still, no nodding, no shaking, no head tilt`。
- **我做了什么**：改 `scripts/build_episode.py` 的 `VISUAL`——原来 `up` 机位写的是 "small natural head movement"，现改为 `head held still, no nodding, no shaking, no head tilt`，`down` 与 `cam` 同步加 `no nodding`。
- **验证**：`py_compile` 通过；运行时读回 `build_episode.VISUAL['up']` 确认为新串，非注释级改动。

## 二、待落地（记下来了，但还没进流水线）

| # | 经验 | 出处 | 为什么还没接 | 接入点 |
|---|---|---|---|---|
| L3 | 切镜会出"呲呲"粉噪，根因是两段音轨拼接处的 DC 台阶；配套 TTS 洗音、de-esser、BGM ducking、两遍 loudnorm | `58b1f4d` @ai-legion | 我们已有两遍 loudnorm，缺 de-esser 与切点粉噪消除；当前成片没人反馈听感问题 | `render_episode.ps1` 的 loudnorm 之前插一级 `adeclick` + `deesser` |
| L4 | 静态镜头加 **4% 缓推**（scale 1.00→1.04）就不呆看 | `7f469b3` @ai-legion | 我们人物镜本身是视频，只有卡片段是静的；卡片加缓推要改 Remotion 的 `Frame` 层 | `src/drama/Scenes.tsx` 的卡片容器 |
| L5 | 字幕字号按句长自适应，长句自动降一档 | `1fe58c3` @liyijin | 已做的是卡片标题（40/48 自适应），台词层还没做 | `src/drama/Film.tsx` 台词渲染 |
| L6 | 去抖用 tmix 参数，配五轨电平（人声/BGM/音效/环境/字幕音）逐个归一 | `d25045e` @李宜晋 | 需先在 8190 上做参数对照实验，才有我们自己的数 | `h3-digital-human` 配方 → 我们复用 |
| L7 | 配音可拆四层导演指令（底色/情绪/口气/重音·气口），重音降到词级 | `3d6a9a3` @liyijin | 我们用 edge-tts，只支持 rate/pitch，四层指令要吃 SSML 或换引擎 | 台词 v4 时评估 |
| L8 | 动效 B 面（排名进度、地球航线、作品墙）可用 Remotion/Three.js 代码渲染出透明片段 | `18a25fd`、`9a86a35` @legion4 | 是另一条能力线，与本流水线互补；先把现有片子跑顺 | `skills/vibe-motion-remotion` |

## 三、不适用（看过，判断不接）

| # | 提交 | 判断 |
|---|---|---|
| N1 | `569df83` @legion4（把 9 个 skill 同步进库） | 同步动作，不是经验 |
| N2 | `852a509`（sync 按 registry 遍历） | 仓库维护，与本线无关 |
| N3 | `cdb15ab`（行业案例库 72 条/24 行业） | 那是"爆款复刻"的文案库，我们走剧情线，选题逻辑不同；可作选题参考但不入库 |

## 四、水位

- 已读提交：截至 `9a86a35`（2026-12-07），全库 66 条
- 已收录：8 条（落地 2 / 待落地 6），不适用 3 条
- 下次增量：跑 `python scripts/learn.py`（自动按 watermark 过滤已读），只处理新提交
