---
name: promo-film
description: 商业产品/门店宣传片的电影感制作能力库——124 张镜头配方卡（10 类）、BGM 拍点卡位、声音设计与逐帧验收。三条实现路线：A 代码渲染（Remotion，出 1080p MP4、可继续改源码）、B 本机零积分（ffmpeg + H3 数字人 + SDXL 素材，不花云端积分）、C 单文件 HTML 动画（PRD 直出、双击可播）。用户要「一句话做一支宣传片」「把产品/门店拍成商业片」「镜头不够电影感」「按音乐卡点剪」「给片子配音效」时使用。
---

# promo-film：电影感宣传片

一句话：**镜头卡管"怎么动"，拍点管"什么时候动"，验收准则管"够不够专业"。**

被反复认可的规律只有一条：电影感来自**运镜 + 光影 + 节奏 + 声音的配合**，不来自炫技动画。批量元素入场靠运动本身，不靠逐个发光。

## 先判断任务范围

| 用户要的 | 走哪 |
|---|---|
| 只处理已有视频/镜头的音效 | 读 `references/sound-design.md` + `references/sfx-sourcing.md`，只做选材/分析/对齐，不动画面 |
| 单个镜头、单个动效 | 从 `references/shots/` 选卡 → 读全文 → 按"参考实现"定位 demo 源码 → 适配素材 |
| 完整一支片 | 先选模式（下面三选一），再进 `references/pipeline.md` |

**三种模式，不合并：**

1. **模板路线**——要跟已验收片子高度相似的效果。读 `template/TEMPLATE.md`，只换素材与品牌信息。
2. **自主自由创作**——要新风格、授权我全权决定。读 `references/pipeline.md`，从产品理解连续推到终检，中途不逐阶段等我确认。
3. **共同创作**——用户要参与关键决策。读 `references/guided-free-creation.md`，在产品简报、视觉方向、镜头映射、最终分镜四处暂停确认。

用户点名某张卡（如"用 `text-as-mask` 和 `card-flock-tumble`"）时，镜头约束已定，不要再问模板不模板。

## 三条实现路线（按本机实测选）

| | A 代码渲染 | B 本机零积分 | C 单文件 HTML |
|---|---|---|---|
| 引擎 | Remotion（Node 22 + npm ci，首次自动下 headless Chrome） | ffmpeg 9.x + H3 数字人 + RealVisXL | GSAP 单 HTML |
| 出片 | 1920×1080 / 30fps / h264 | 1080×1920 / 24fps / 48kHz | 浏览器播放，可录屏 |
| 能用镜头卡 | 全部 124 张（源码级） | 运镜/卡点/字卡/转场类（几何层），代码动画类受限 | 中（场景级） |
| 有真人出镜 | 否（纯界面/图形） | **是**（H3 音画联合，照片+配音出人） | 否 |
| 成本 | 0（本地渲染） | **0**（不花云端积分） | 0 |
| 适合 | 产品/App 发布片 | 门店老板口播 + 行业素材 | 快速出 PRD 演示动画 |

- A 路线：`template/` 是完整可渲染工程，`npm install && npx remotion render src/index.ts <Comp> out/promo.mp4`。
- B 路线：走 `scripts/local_assemble.py`，本机已跑通的参数都在里面（含 H3 去抖、五轨电平、响度落点）。
- C 路线：`vendor/jit-motion/`，读它的 `SKILL.md`，产 `python3 scripts/validate.py out.html` 必须打印 OK 才交付。

## 阶段流程（自主自由创作，不逐段等确认）

0 产品检查（只读）→ 1 产品简报 → 2 视觉方向 → 3 镜头映射 → 4 素材采集 → 5 逐镜头实现 → 6 声音 → 7 终检。

细节在 `references/pipeline.md`。三个硬约束：

1. **复刻真实页面必须用真实截图**（起 dev server + 无头浏览器全页 2x 截图 + layout.json 坐标），手搓 UI 只用于非复刻场景，且达不到出版级就回截图路线。敏感数据（客户/内部/密钥）采集前冻结并脱敏。
2. **视觉语言必须从产品自身长出来**，不能另造一套"宣传片皮肤"。字体、字号层级、栅格、圆角、色板全部从原站 computed styles 提，写进设计 spec 后再动。走镜头卡只继承镜头结构与运动语法，蒙皮必须换。
3. **每个镜头只讲一个动效，关键信息落定后必须呼吸。** 一种手法全片只当一次主角；品牌字标落定 hold ≥1s，批量动效收尾留 0.5s 静止，开场主体动作给足 3s。历史反馈全是"放慢/停留"，没有一次"太慢"。

## 卡点（有 BGM 就必做，早于分镜）

顺序不能反：**先分析节奏 → 再分镜**。用 `scripts/beat_grid.py`：

```powershell
& $py scripts\beat_grid.py --audio bgm.mp3 --out beat.json --dur 15
```

它出 `bpm / period / first_beat / beats[] / downbeats[]` 和推荐的 xfade offset 表。
时间线用拍号写（`beatF(n)`），**稀疏重音钉真实瞬态、不用网格插值点**；渲完从成片抽音轨回测，切点误差 ≤3 帧才算过。

两条硬规矩：
- **卡拍管时机不管幅度**：整画面/相机层的节拍冲击全片 ≤3 处，其余拍点只动元素层。
- **60% 剪辑点踩 downbeat、30% 踩 backbeat**，全踩 downbeat 会读作机械。

方法论全文 `references/music-beat-sync.md`。

## 声音（缺声音会掉一半完播）

声音句式是 `riser → impact → sparkle`。五轨电平（本机实测可用）：

| 轨 | 量 | 备注 |
|---|---|---|
| 人声 | 主导 | 0s 起 |
| BGM | 0.28 | 纯器乐，先 ASR 验无歌词 |
| 拟音 SFX | 中 | **J-cut 提前 0.3～1.2s**，填口播后的空白 |
| 低频/火声 | 低 | 产品镜起，尾段渐弱 |
| 环境底 | 极低 | 全片 |

响度落点：`volume=3.0dB + alimiter=limit=0.76:level=false + aresample=48000` → **-16.1 LUFS / 真峰 -1.5dBFS**。`alimiter` 的 limit 上限是 1，别写 0.8 以上去赌峰值。
SFX 从 Freesound 按需取（CC0 优先），下载后自动记来源+哈希+测量，别把 MP3 预览标成无损。规则见 `references/sfx-sourcing.md`。

## 验收（交付前必跑，不许跳）

```powershell
& $py scripts\qc_video.py --video out.mp4 --audio bgm.wav
```

四项机检：**帧间抖动（相邻帧梯度相关 ≥0.95）/ 黑场（>0.15s 判废）/ 响度（-16～-14 LUFS、真峰 ≤-1dBFS）/ 版式（抽帧看溢出与安全区）**。
再加 `references/aesthetic-rules.md` 全文过 checklist + `references/final-review.md` 独立终检——**制作者对自己产出有确认偏差，首检永远不能直接交给用户**。

## 本机已验证的工程结论（照做省半天）

1. **H3 数字人"抖"要分场景**。根因是逐帧重建（帧间结构相关 0.84），不是机位漂移（实测 1px）也不是超分。但**治它别用 tmix**：tmix 是相邻帧平均，人一说话每帧嘴型不同，平均出来就是双嘴/三嘴（`1 1 1` 最糊，`1 6 1` 仍上下两排牙交错）。正解是 **raw 帧直接超分、不做时域平均**，实测相关 0.988/0.991/0.990，比 tmix 版 0.977 更高。tmix 只留给无人物镜。
1b. **双影三个来源，逐个排**：①tmix 时域平均（人有动作时必叠）；②镜头间 xfade 交叉溶解 0.2s 会让两张不同文案的卡片文字重叠=字叠字，**卡片之间一律硬切 concat**；③码率太低（1080×1920 只有 2.2Mbps），卡片小字和渐变会糊，用 `-crf 14 -preset slow` 到 2.8Mbps。
1c. **判影法**：抽帧把嘴部裁出放大 3 倍，与原帧并排；牙齿出现"上下两排/多道竖白线"就是叠影，不是原片糊。
2. **文字卡别用纯黑底**。三张深色卡连排 7 秒会被 `blackdetect` 判成 2.79s 黑场，观众以为卡住。底用实拍图高斯模糊 24～46 + 压暗 0.34～0.62。
3. **暗渐变必须贯穿全宽**：0～620 均匀 + 620～1080 幂次淡出。中途截断会留一条竖直硬边，一眼看出是新手。
4. **卡片内不要再 fade in**：外层 xfade 已过渡，内层再淡就是双重变暗。
5. **H3 提示词写死锁机位也可能推镜**（107 帧尤其），首帧必须头肩裁 768，`length=90`。
6. **相邻两个静态镜是大忌**，一静必须接一动。
7. **6 字主标别超 116px**，138px 会溢出画框。

## 什么时候读哪个文件

| 时机 | 读 |
|---|---|
| 模式未定 | 先做最小只读产品检查，再给三模式 + 推荐依据 |
| 自主创作 | `references/pipeline.md` |
| 共同创作 | `references/guided-free-creation.md` |
| 已选 BGM | `references/music-beat-sync.md`（先分析再分镜） |
| 模板路线 | `template/TEMPLATE.md` 全文 |
| 分镜 | `references/sequences/` 桥段模板 + `scripts/pick_shots.py` 扫卡 |
| 逐镜实现 | 该卡全文 + demo 源码全文 + `template/src/` 对应组件 |
| 声音 | `references/sound-design.md` + `references/sfx-sourcing.md` |
| 验收 | `references/aesthetic-rules.md` + `references/final-review.md` + `scripts/qc_video.py` |
| 交付后继续改 | `references/workbench.md`（浏览器多轨编辑器） |
| 导剪映工程 | `references/jianying-export.md` |
| 发社交平台 | `references/publish-upload-post.md`（先 dry-run，结果 unknown 不许重跑） |

## 资产

- `references/shots/<类别>/<卡名>.md` — 124 张卡，10 类：opening 11 / camera 10 / data 5 / effects 15 / interaction 11 / outro 6 / rhythm 8 / transition 15 / typography 22 / ui-entrance 21。每卡带 frontmatter（一句话/适用/时长/能量/标签）+ 意图 + 动效核心 + 参数表 + 已知坑 + 参考实现。
- `references/sequences/` — 全片骨架桥段。
- `template/` — Remotion 成片模板（A 路线）。
- `vendor/jit-motion/` — PRD → 单文件 HTML 动画（C 路线）。
- `scripts/` — `pick_shots.py`（检索卡/出分镜草稿）、`beat_grid.py`（BPM 与拍点）、`local_assemble.py`（本地合成）、`qc_video.py`（四项机检）。

## 来源与许可

- 镜头卡库 / 流水线 / 验收准则 / Remotion 模板：**video-shotcraft**（Vincent Wei，Apache-2.0），原文收录，见 `LICENSE-video-shotcraft.txt`。
- 单文件 HTML 动画：**jit-motion**（jitOffice），见 `vendor/jit-motion-LICENSE.txt`。
- 本机工程结论（H3 去抖、五轨电平、响度落点、排版红线）来自本项目 `h3-digital-human` 的实测。
- 免费商用；唯一要自行确认的是 **Remotion 引擎的独立许可**（个人与小团队免费，公司可能需要付费）。发到社交平台时 @ 作者纯属自愿，不强制。

## 本地服务卖货片：商业化七件套（实测，2026-12）

纯"手艺宣言"没有购买欲。本地服务/门店片要成交，7 个商业符号缺一不可，缺哪条观众就少一个下单理由：

1. **价格锚点前置**：第 2 个镜头内出现明确价（`¥780/㎡`），并写"含板 含装 含五金"——价格必须带"含什么"，裸价会被默认低配。
2. **省钱机制**：划线原价（`1200 起`）+ 差额换算成他家能懂的单位（`一平省 420` / `一百平省四万二` / `省下够买台烟机`）。只写"便宜"无效。
3. **成品诱惑镜**：2~3s 纯画面，暖光实景、抽屉半开、金属拉手、有生活痕迹。这是"想拥有"的唯一来源，不能全是手艺证据。
4. **包含清单**：`780 里含什么` 三条（柜体+门板+五金 / 量尺+设计+安装 / 三年质保）。化解"低价=低配"疑虑。
5. **排期限量**：`本月只接 8 家` + 进度条 `已定 5 家 / 还剩 3 位` + `定金留位`。稀缺必须有数字和规则，否则是空话。
6. **本地可信**：`在富阳` / `装完能上门找` / `老客户转介绍占七成`。本地生意的信任来自"跑不掉"。
7. **行动口令**：`评论区打「量尺」，我私信你`。要一个低门槛动作，不要求直接下单。

排版上：卡片内容只占上半 1/3 会显空，必须用「包含清单 / 补充论点 / 底部信任栏（在富阳·板材十八年·仓库在城东）」把下半填满；底色偏亮的实拍图压字前要单独加 scrim（从 y=1160 起 alpha 升到 214），否则白字发糊。

时长：这套结构 10 镜 / 30s 是下限，六镜装不下七件套。

## 与 local-biz-video 的边界（实体/本地生意必看）

promo-film 只管"怎么把素材做成片"。**素材本身的真实性由 `local-biz-video` 负责。**

硬约束三条：

1. **实体实力镜头（厂、仓、产线、工地、门店）不能用 AI 生成图。**
   《人工智能生成合成内容标识办法》2025-09-01 施行：AI 生成视频须在起始画面加显著标识（文字高度≥画面最短边 5%，持续≥2 秒），并写元数据隐式标识；抖音会自动加"疑似使用了 AI 生成技术，请谨慎甄别"。实体片挂了这个标，等于自证没有实体。
2. **AI 图只允许出现在版式、信息卡、示意图三处**，且必须标识。
3. **第一人称口播不用 TTS。** 机器腔一出现，观众立刻归档为广告。要真人出声，保留现场声。

一句话：**promo-film 能把片子做好看，但没法把片子做真。真必须来自实拍。**

## 竖屏排版片（GEO/知识类，2026-12 实测可复用）

`template/src/geo/` 是一套现成的 9:16 纸墨排版片工程，改文案即可复用：

- `geo-shots.ts`：唯一事实源，`SHOTS` 里改 `from/to/kind/文案`，导出 `TOTAL/PAGES/pageOf`。
- `GeoFrame.tsx`：纸底 + 60px 竖栅格 + 页眉 `GEO VISIBILITY` + 页码 + 顶部进度 + 裁切角标 + 页脚 + 版式注释；导出色板 `C`（paper/paperHi/ink/accent/muted/line）、`SERIF`(SimSun)、`MONO`(Consolas)。
- `Scenes.tsx`：`Open / Assert / Step / Scale / Cols / Flow / Outro` 七个版式，统一「逐词压印」入场（opacity+scale+blur），`Line` 支持行内强调词走琥珀斜体。
- `GeoFilm.tsx`：按 `SHOTS` 排 Sequence + 暖白闪（切点 ±5 帧）+ SFX 钉帧表。
- `Root.tsx` 已注册 `GeoVertical`（1080×1920 / 30fps / durationInFrames=TOTAL）。

渲染：

```
npx remotion render src/index.ts GeoVertical out/geo.mp4 --codec=h264 --crf=18 --concurrency=4
```

竖屏排版四条硬经验：

1. **内容宽度按 952（左右各 64）算**，主断言字号 ≥90 才有力；标题两行不要超 9 字/行。
2. **刻度/标签类每列宽 ≥210**，字号 34 起，加 `whiteSpace:'nowrap'`，否则"1–2 次"会折成两行。
3. **页脚、版式注释这类 mono 小字上下至少隔 50px**，否则在手机上是糊成一团。
4. **大号背景序号（01/02）不要压标题**：字号 210 + 与标题留 20px 间隙，靠 opacity 0.16 出层次，别靠重叠。

两个必踩的坑：

- **chrome-headless-shell 下载不动**：Remotion 默认从 `storage.googleapis.com` 拉浏览器，国内直接卡死（日志停在 `Downloading Chrome Headless Shell`）。在 `remotion.config.ts` 加
  `Config.setBrowserExecutable('C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe')` 即解，之后 bundle 正常。
- **单遍 loudnorm 不准**：SFX-only 素材动态大（LRA 14），单遍 `loudnorm=I=-15` 实测会偏到 -12.8 LUFS / +0.9 dBTP。必须跑两遍：第一遍 `print_format=json` 拿 `input_i/input_tp/input_lra/input_thresh/offset`，第二遍带 `measured_*=...:linear=false`，实测落在 -15.2 LUFS / -1.60 dBTP。
- 提响度那一步用 `-c:v copy` 只重编码音频，画质零损失。


## 科普竖屏 v2：机制图 + 数据锚点 + 数字人锚点（2026-12 实测，48.9 秒 8 镜）

上一版是「精致字卡」，用户判「剪辑 low、没学到科普精髓」。根因不是排版功力，是**没有一镜在画机制**。
字卡再精致也只是「把话写好看」，科普片是「把理画出来」。这一版补的就是这个缺口。

### 科普六律（拆 4 条万赞硬核科普得到，逐条自查）

| # | 做法 | 反例 |
|---|---|---|
| 1 | 数字锚点开场（560 吨 = 5760 辆小汽车） | 平铺直叙「客户不搜百度了」 |
| 2 | 反常识钩子（「恰恰相反」「本该…却…」） | 陈述句开场 |
| 3 | 因果咬合，每句是上句的结果 | 九页并列 |
| 4 | 视觉指路（「你看这个剖面」） | 眼睛不知看哪 |
| 5 | **机制可视化**（剖面/流向/实验） | 只有字卡 ← 最致命 |
| 6 | 高信息密度（每 3–5 秒一个新数字） | 每页 5 秒一句话 |

### 两个新组件（`src/geo2/`）

- **`Mech` 机制图**：搜索框 → AI 圆节点 → 三条贝塞尔分叉 → 三个槽位（两个填名、一个虚线「?」+「← 你在这里」）。
  坐标：标题 top 380 / 搜索框 top 640 / `AIY=688` / `SY=[540,684,828]`、`SH=96` / 槽位 `SX=800`、`SW=224` / 结论块 top 1054。
  动效顺序：框弹入（spring）→ 逐字打字（每 2.2 帧一字）→ 箭头生长 → AI 弹入 + 外环脉冲 → 三线 `strokeDashoffset` 生长（每条错 8 帧）→ 槽位错 9 帧弹入。
- **`BigNum` 数据锚点**：大数字 `interpolate` 滚动（60 帧到目标）+ 54 根细竖线阵（每根错 1.4 帧长出）+ 3 个「号位」框（错 10 帧弹入）+ 左右轴标（「全国登记在册」/「AI 一次念的」）。
  **轴标是必须的**——没有轴标，竖线阵和号位就是两个不相干的图形。

### 数字人只做锚点，不做全片

`h3-digital-human` 的 H3 单镜只稳「坐着说话」、224s/条、必须换原声。
48 秒全片拆 9 段 = 36 分钟，且九段人脸微动不同，拼接处会「抖」。
正确配比：**开头 3–5 秒钩子 + 结尾 5 秒承接，中间 40 秒交给机制图**。
- H3 参数：`--length 124`（5.17s）/ `--size 768` / `steps 8` / 提示词必须写 `locked-off static camera, no zoom, no push-in, no dolly`
- 只取画面，音轨换旁白原声
- 数字人镜不加 whoosh，切点进人声更干净

### 这一版新增的四个坑

1. **PIL 裁方形图越界会补黑边**：`crop((l, top, l+side, top+side))` 里 `top+side > h` 时 PIL 不报错，直接补黑。数字人画面底部一条黑带就是这个。改法：`side` 留余量（1536 图用 1280 边长、top 46）。
2. **ComfyUI 队列会被并发执行线清空**：提交后必须用返回的 `prompt_id` 查 `/history`，`{}` 就说明被清掉了，要重提；不能只看「提交成功」。
3. **字幕别和按钮写同一句**：镜头字幕「想自己测一遍，评论区打可见性」+ 下方按钮同样文字 = 观众一瞬间不知道看哪。字幕只留情绪（「想自己测一遍？」），动作交给按钮。
4. **旁白不要写英文缩写**：中文音色读到 `AI` 会切英文发音单元，音色当场跳变（用户原话「读 AI 的时候声音就变了」）。旁白写「人工智能」或「它」，画面文字仍可写 AI。

### 复跑命令

```
npx remotion render src/index.ts GeoV2 out/geo_v2.mp4 --codec=h264 --crf=18 --concurrency=4
```

时间线在 `src/geo2/timeline.ts`，按旁白实测时长手工排：每页 `6 帧入画 + ceil(dur*30) + 10 帧收尾`。

## 补充实测坑（2026-12 剧情片验证）

- **数字人必须与旁白同帧起播**：旁白从 `s.from + LEAD(6帧)` 起，`ClipLayer` 必须接收 `delay={6}` 并用 `<Sequence from={delay} layout="none">` 包住 `OffthreadVideo`，否则画面嘴已动、声音晚 0.2 秒（用户会直接看出"嘴型没对上"）。
- **本地 Wan2.2 TI2V-5B（4070TiS 16G / 480×832）画不了剧情主画面**：大幅动作 121 帧 20 分钟出片但第 2 秒五官崩坏；微动 prompt 97 帧 340 秒虽稳，却整体发软过曝、没有真人质感。人物近景统一用 H3（768 音频驱动），屏幕/表格/搜索结果用 Remotion 直接画，别拿 5B 硬扛。
- **WanVideo 的 T5 节点不吃 fp8_scaled**：传 `umt5_xxl_fp8_e4m3fn_scaled` 报 `fp8 scaled is not supported`，必须 `umt5_xxl_bf16_local.safetensors`。
- **Wan2.1 I2V-14B 不能套 TI2V 的 EmptyEmbeds 架构**：报 `tensor 60 vs 30` 通道不匹配，是死路。
