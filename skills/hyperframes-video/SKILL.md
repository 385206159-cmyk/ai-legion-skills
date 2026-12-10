---
name: hyperframes-video
description: 用 HyperFrames 把脚本 JSON 生成可复现的 9:16 HTML 动画视频并渲染 MP4。适合企业获客短视频、不露脸口播、屏幕录屏、后台/聊天/参数表演示、图表和批量出片。负责建项目、校验、渲染、质检和交付。
---

# hyperframes-video

把一条短视频从“手工堆 ffmpeg 命令”改成“脚本 JSON → HTML 时间轴 → 确定性 MP4”。同一份输入，每次渲染结果一致；改文案只改 JSON，不改命令。

## 什么时候用

- 要做 9:16 企业获客短视频、产品介绍、诊断实录、后台/聊天/参数表演示。
- 要批量出片，同一套版式换行业、换客户、换数字。
- 要可复现：同一脚本重跑，时长、分辨率、帧率、字幕位置一致。
- 要 HTML 动效：推近、扫描线、数字跳变、列表逐条入画、硬切。

## 什么时候不用

- 真人数字人口播、照片驱动口型：本技能不生成数字人，不要拿静态图推拉冒充。
- 长视频自动切片、播客/访谈高光：用 AutoClip。
- 已有素材的精剪、去静音、横转竖、响度标准化：用 ffmpeg-skill。
- 16:9 横版：当前模板只保证 1080×1920 竖版，横版要另做版式，不要直接套。

## 输入：video.json

最小结构：

```json
{
  "name": "客户打开你的站，3秒就关了",
  "slug": "yxnr-3s-45s",
  "duration": 45,
  "brand": { "name": "佑心宁容", "site": "youxindev.cn" },
  "audio": "F:\\path\\旁白.wav",
  "scenes": [
    { "type": "hook", "start": 0, "duration": 4, "kicker": "富阳 · 纺织厂官网诊断", "title": "客户打开你的站，\n3 秒就关了", "sub": "不是没流量，是流量来了就走。", "stat": "3s", "stat_label": "留给首屏的时间" }
  ]
}
```

- `start` / `duration` 用秒，必须连续，最后一场结束时间等于总时长。
- `audio` 可选。给本地 wav/mp3 路径，会复制进 `assets/` 并作为整条音轨渲染。
- 图片用本地绝对路径，会复制进 `assets/`；远程 URL 不保证渲染时可达。
- 所有数字、客户名、案例必须来自真实输入；演示数据在 `caption` 里写明“脱敏演示/非真实客户”。
- **合规硬线：片内不出现域名/二维码/电话/微信/“看主页”类话术。** `end` 幕的 `site` 默认空串（不渲染），要写域名必须显式传且自行承担审核风险——抖音自律公约与 DOU+ 都把“视频含链接、站外导流”列为禁止项，星图预审直接驳回。详见仓库 `docs/31-发布合规-片内域名与导流红线-2026-12-10.md`。

## 场景类型

| type | 用途 | 关键字段 |
|---|---|---|
| `hook` | 前 3 秒钩子 | `kicker` `title` `sub` `stat` `stat_label` |
| `browser` | 旧站/新站首屏、网页 mock | `url` `lines[{label,note,hot}]` `foot` |
| `metric` | 一个数字打穿 | `value` `unit` `label` `note` |
| `bullets` | 3—5 条问题/卖点 | `items[{title,note}]` |
| `spec` | 参数对照表 | `rows[[key,value]]` |
| `chat` | 微信/客服对话 | `messages[{side,who,text}]` `tag` |
| `split` | 旧 vs 新、前 vs 后 | `left/right{kicker,value,title,lines}` |
| `image` | 工厂/现场/截图全屏 | `image` `image_caption` |
| `quote` | 一句判断/老板观点 | `quote` `by` |
| `chapter` | 黑底标题卡 / 目录卡（教程片章节页） | `title` `kicker` `note` `tone` `items[{no,title,note,tone}]` |
| `end` | 品牌+CTA | `title` `cta` `brand` `site` |

## 章节卡 / 目录卡（`chapter`）

教程类、清单类片子靠它分章：**黑底 + 白粗体大标题 + 红线 + 一行彩色注**，一屏只讲一件事。对标"本地部署工作流获取渠道"那类横屏教程的标题页，已移植成 9:16。

```json
{ "type": "chapter", "start": 4, "duration": 5, "kicker": "坑一 · 昨天刚踩",
  "title": "模型路径\n对不上", "note": "拿到别人的工作流，先核对这三个加载器", "tone": "green",
  "items": [
    { "no": "1", "title": "UNETLoader 找不到主模型", "note": "子目录放错", "tone": "red" },
    { "no": "2", "title": "CLIPLoader 找不到文本编码器", "note": "文件名一字不差", "tone": "red" }
  ] }
```

- `title` 里用 `\n` 断行，8—10 字一行最稳（104px 字号，840px 内容宽）
- `tone` 只上在注上：`green` 正向 / `gold` 中性提醒 / `red` 踩坑；正文永远白字，这是"只准一个强调色"的纪律
- `items` 最多 4 条，多了必须拆两屏；每条 `note` 控制在 16 字内
- 样板：`examples/章节卡_12s.json`（标题卡 + 4 条目录 + 3 条避坑，12 秒，已实测渲染）
- 完整 85 秒清单型脚本：`examples/ComfyUI三个坑_85s.json`（hook + 目录 + 3 个坑 + 验收线 + end，配 `caption` 即口播稿）
- **带配音的成片样板**：`examples/ComfyUI工作流怎么拿_63s.json`——`subtitle` 字段 + `voice_direct.py` 导出的 offsets 直接回写 `start/duration`，一套动作出 63 秒有声片

### `subtitle`（底中字幕，任何幕可用）

`caption` 是左侧"引文条"（信息卡语气），`subtitle` 是底中黑底白字幕（口播片语气）。二者互斥：要念给人听的用 `subtitle`。

- 最大 880px 宽、40px 粗体，一屏 ≤ 14 字最稳，超了换行会压到画面下缘
- 字幕写"要点"而不是逐字复述台词：念的和看的一样，观众会走神
- `chapter` 幕自动隐藏字幕（标题卡自己就是信息），不要在 chapter 上再挂 `subtitle`

**注意**：`chapter` 幕的页码用的是 `#7a7a7a`（纯黑底上对比度 4.6:1）。别把页码调暗回去——`check` 的 contrast 会直接报 `contrast_aa_failure`。


1. **写脚本 JSON。** 先定钩子、代价、证据、机制、反转、动作；不要先堆画面。
2. **建项目。** 在技能目录执行：
   ```powershell
   .\scripts\build.ps1 -Script .\examples\客户3秒关站_47s.json -Out F:\cc\vp\tmp\hf_yxnr_47s
   ```
3. **校验。** 先 `check`，看 lint/runtime/layout/contrast；有 error 必须修，warning 逐条判断。
   ```powershell
   .\scripts\check.ps1 -Project F:\cc\vp\tmp\hf_yxnr_47s -SafeZone standard
   ```
   `-SafeZone standard` 是默认值（10% title-safe，适合抖音/视频号）；要按 TikTok/Reels/Shorts 严格检查时传 `tiktok`/`reels`/`shorts`。
4. **配音（可选）。** 有口播时先按「四层导演指令」写 `导演指令.json` 再合成，不要整段丢 TTS：
   ```powershell
   python .\scripts\voice_direct.py -Spec .\导演指令.json -Out .\旁白_导演版.wav
   ```
   时长变了就按 `voice_direct_map.json` 的 offsets 重算场景 `start/duration`。
5. **抽帧看画面。** 不要只看 check 通过：
   ```powershell
   & "F:\cc\products\_dsh_home\tools\hyperframes\node_modules\.bin\hyperframes.cmd" snapshot F:\cc\vp\tmp\hf_yxnr_47s --at 1,6,12,22,32,42
   ```
6. **渲染+质检。**
   ```powershell
   .\scripts\render.ps1 -Project F:\cc\vp\tmp\hf_yxnr_47s -Output F:\cc\vp\tmp\hf_yxnr_47s\renders\客户3秒关站_47s.mp4 -Quality delivery
   ```
   `render.ps1` 自动设置系统 Chrome、关闭 GPU 截图路径、跑 `ffprobe`，输出时长/分辨率/帧率/音频/SHA256。
7. **交付。** 给 mp4 路径、时长、分辨率、音轨、SHA256；没验证到的写“待验证”。

## 配音：四层导演指令

不要把整段文案直接丢给 TTS。同一个声音只要给对指令，就能从“机械棒读”变成“人在说话”。参考爆款拆出来的四层：

| 层 | 作用 | 写什么 | 落到参数 |
|---|---|---|---|
| 底色 | 声线身份 | 年龄、性别、胸腔共鸣、略哑、不端播音腔 | `voice` + 基线 `rate/pitch/volume` |
| 情绪 | 整句的劲 | 笃定、略急、无奈、冷漠疏离、克制隐忍、戏谑调侃、温柔安抚 | 整句 `rate/pitch/volume` 偏移 |
| 口气 | 句内走向 | 句尾下沉、前紧后松、收着说、温和落地、上扬挑衅 | 首块/末块的额外偏移 |
| 重音 + 气口 | 哪句顶出来、哪里换气 | 要重读的词、每块后停多少毫秒 | 优先整句保留标点换气；词级重读是可选开关，默认关 |

**第一条规矩：一句台词一次合成。** 同一句话切成 6—10 个 2—3 字的碎片，每片重新起音、音高各偏几 Hz，拼起来就会“发抖、打颤”，实测被人一耳否掉。标点自带的气口已经够用；要重音就让整句速率略慢、音高略抬，不要按词切。

写一份 `导演指令.json`（示例见 `examples/导演指令_示例.json`：按句给 `voice/rate/pitch/volume/emotion`，`chunks` 默认一条=整句、`pause` 留 0），然后：

```powershell
python .\scripts\voice_direct.py -Spec .\导演指令.json -Out .\旁白.wav -PauseScale 0.9
```

产物：`旁白_导演版.wav`（48k 立体声）、`voice_direct_map.json`（逐行 offset / 逐块时长与是否重读）、同名 `.srt`。

要点：

- `-PauseScale` / `-RateBump` 用来压总时长。按块切开后气口会累加，句子多时先按 1.0 跑一遍看总时长，再缩气口、提速，别回头删文案。
- 每个片段必须削掉首尾静音（脚本内已做 `silenceremove`）。edge-tts 每段自带 0.6—1.0s 静默，不清掉会被块数放大，10 句能拖到 130 秒（已踩过）。
- 重读词单独切块会带来一次重新起音；短片段（2—3 字）切多了不只是“跳”，是整条听着发抖。词级 `stress` 只在确认整句版过关后再试，且一段最多切一次。
- 音高不要在一句话里来回跳。整条旁白 `pitch` 控制在 -3 至 -6Hz 之间，跨句差值不超过 2Hz，否则人耳会听出“一会儿高一会儿低”。
- 时长变了必须回写视频 JSON：一句旁白 = 一个场景，场景 `start/duration` 直接用 `voice_direct_map.json` 的 `offsets` 重算，脚本可参考项目里的 `make_director_json.py`。

## 运行环境

- Node.js >= 22.19（本机 v22.23.2）
- FFmpeg + FFprobe（本机 `C:\Tools\ffmpeg\bin`，ffprobe 9.1）
- Chrome（`C:\Program Files\Google\Chrome\Application\chrome.exe`）
- HyperFrames runtime：`F:\cc\products\_dsh_home\tools\hyperframes`
- GSAP 本地文件：`vendor/gsap.min.js`，不依赖 CDN。
- 中文字体：`vendor/fonts/NotoSansCJKsc-Regular.otf` 与 `Bold.otf`，随项目复制，不依赖系统字体或 Google Fonts。

`render.ps1` 会设置：
```powershell
$env:HYPERFRAMES_BROWSER_PATH = "C:\Program Files\Google\Chrome\Application\chrome.exe"
```
不要依赖 `hyperframes browser ensure` 下载；本机下载 `chrome-headless-shell` 会失败，系统 Chrome 可用。

### 渲染坑：卡在 `Checking browser` 转圈（已实测复现 2 次）

现象：`hyperframes render` 起手就停在 `Checking browser`，日志持续刷同一行，`-o` 指定的 mp4 永不出现，stderr 空。等 10 分钟也不会自己恢复。

根因：CLI 默认走 "browser ensure"，去拉 `chrome-headless-shell`；本机代理下该下载恒为 0 字节，进程死等。**不是项目、不是 HTML、不是字体的问题**。

修法（一行）：渲染前设环境变量指向系统 Chrome，再跑：
```powershell
$env:HYPERFRAMES_BROWSER_PATH = "C:\Program Files\Google\Chrome\Application\chrome.exe"
```
实测：补上该变量后，1920×1080 / 15s / 450 帧 `-q high --fps 30` 用 36.7s 渲完（`setup 3.5s · capture 23.3s · encode 6.2s`，6 workers，hardware gpu）。**排查顺序固定为：先设这个变量，再去怀疑项目**，别在 HTML/字体/GSAP 上耗时间。

### 渲染坑：片子渲出来了，但每一幕都是「静止画面」（已实测踩过）

现象：渲染正常结束、mp4 时长/帧数都对，但抽帧一看幕内完全不动（数字不动、字不逐个入、只有硬切在跳）。日志里有一行：

```
[sub_timeline_readiness_timeout] Sub-composition timelines did not become ready within 45000ms (still unregistered: main)
setup 49.0s · capture 30.6s
```

根因：自写 `<script>` 里有一处 **JS 语法错误**（本例是 `split(/(<br\s*\/?>/i)` 少一个右括号），脚本整段没执行到 `window.__timelines['main'] = tl`，渲染器等 45s 后放弃，退回「静态首帧」路径。`setup` 时间暴涨到 45s+、成片体积明显偏小（15s 片从 10.5MB 掉到 1.4MB）都是同一个信号。

排查顺序（固定）：

1. 抽脚本用 node 验语法，**不要靠肉眼**：
   ```powershell
   python -c "import re,pathlib;h=pathlib.Path('index.html').read_text(encoding='utf-8');b=re.findall(r'<script>([\s\S]*?)</script>',h);pathlib.Path('chk.js').write_text(b[-1],encoding='utf-8')"
   & 'F:\软件\nodejs\node.exe' --check chk.js
   ```
2. 看 `setup` 秒数：正常 3—5s；>40s 基本就是这条。
3. 修完重渲，`setup` 回落 + 体积翻倍即修复。

配套两条硬规矩：
- **不要用 `onUpdate` 做数字滚动**（`tl.to(obj, {onUpdate: ...})`）。渲染器逐帧 `seek` 默认 `suppressEvents:true`，`onUpdate` 不触发，成片里数字永远停在 0。要跳数字就放静态文本 + `back.out` scale 入场，或直接用真值。
- 每写完一段自写动效脚本，渲染前先 `node --check`；这比渲完再抽帧便宜得多。

## 质量门

- 时长误差 ≤ 0.1s；分辨率 1080×1920；帧率 30fps；有音频时必须是 48kHz 立体声或明确标注单声道。
- 每个场景只讲一件事；平均 3—5 秒一切；硬切为主，不靠花哨转场遮内容。
- 首屏 3 秒内出现“客户的代价”，不是公司自我介绍。
- 画面内文字不重复字幕；底部字幕只保留口播，不把结论再烤一遍。
- 演示数据必须标“脱敏演示/非真实客户”；真实客户案例才可写客户名。
- `check` 0 error；warning 要逐条解释，不能默认忽略。
- 当前单文件 9 场景会报 `nested_structure_needs_subcomposition` 和 `timeline_track_too_dense`，这是 Studio 可编辑性提示，不影响渲染；超过 12 场景再拆 `compositions/` 子合成。
- 音频元素必须带 `id="main-audio"`；没有 id 时 HyperFrames 会静默丢弃音轨（已踩过）。
- 第 0 帧就要有字：短视频封面取第一帧。首场 `start` 设 0（别留 lead 空档），且首场 `.anim` 不做渐入（构建脚本已对 `start<=0.02` 的场景直接 `set` 可见）。
- 成片必须量响度：`ffmpeg -af loudnorm=...:print_format=json -f null -` 读 `input_i`，不达标就 `-c:v copy` 只重编音频；别直接发原始渲染（实测会低到 -22.9 LUFS，手机外放发虚）。**目标值按投放平台定**：抖音/视频号走 **-14 LUFS / TP ≤ -1.5**（实测抖音归一在 -12~-12.2，给 -14 留余量，且不炸音）；纯站内播放/长视频库可 -16。

## 素材：本地 SDXL 出图（ComfyUI 起不来时的等价通道）

成片质感一半靠素材。空镜/底图先在本地出，不烧云端积分：

```powershell
$env:HF_ENDPOINT = "https://hf-mirror.com"   # 国内直连 HF 会卡在配置拉取
F:\cc\vp\models\acestep_venv\Scripts\python.exe scripts\gen_plate_sdxl.py `
  --prompt "dark textile mill, long row of steel looms, warm side light on a roll of raw fabric, dust, black and gold tone, no people, no text" `
  --w 832 --h 1216 --steps 30 --cfg 5.5 --out <项目>\assets\plate_factory.png
```

- 权重：`F:\Comfy-Desktop\ComfyUI-Shared\models\checkpoints\RealVisXL_V4.0.fixed.safetensors`（写实向，SDXL）。
- 解释器必须带 CUDA（acestep_venv，torch 2.6+cu124，RTX 4070 Ti SUPER，28 步约 8 秒）。
- ComfyUI Desktop 的 `standalone-env` 没有 torch，直接跑 `main.py` 会 `ModuleNotFoundError`；别在那上面耗时间。
- Muse 通道（`bridge\muse_supply.py` → muse-cli）在本机无代理时 20 秒超时，不可用；要恢复得先让 muse-cli 能联网。
- 竖版安全尺寸 832×1216，1080×1920 成片用 `object-fit: cover` 铺满；底图叠 `.bg-veil` 才压得住大字。
- 底图必须给 1.06→1.0 的缓慢推镜（`tl.fromTo(photo, {scale:1.07}, {...})`），否则首帧是冻结画面，抖音判定“静态图”。
- 人像/产品主体不要靠 SDXL 硬编，容易崩手崩眼；本机另有 BiRefNet/IP-Adapter，另开流程。

## 限制

- 当前只保证 9:16 竖版；横版/方版需要另写布局。
- 不做数字人、不做口型、不做真人换脸。
- 不做长视频高光切片；那属于 AutoClip。
- 不做复杂多轨混音/ducking；旁白和 BGM 的混音用 ffmpeg-skill 或独立混音脚本。
- 配音导演只到 prosody 参数级（声线、速率、音高、音量、气口、重音），不做情感参考音频克隆、不做真人口型；要克隆音色得另接声音克隆模型。
- 重音是“块级”控制，不是字级；字级只做到把重读词单独成块。
- HyperFrames 的 `check` 会启动 Chrome，首次较慢；渲染 10 秒约 20 秒，47.5 秒实测 65 秒（软件 GPU，6 workers，1080×1920/30fps）。

## 交付格式

```text
产出：<mp4 路径> + <项目目录> + <video.json>
验证：<ffprobe 摘要> + <check 结果> + <抽帧路径>
限制：<未验证项/依赖>
下一步：<唯一建议>
```
