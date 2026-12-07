---
name: geo-drama-pipeline
description: GEO/SEO 获客竖版剧情短视频流水线。一个话题卡（7 句台词 + 4 张卡）进去，一条 36-40 秒带人物出镜的成片出来：自动配音、算时间轴、提交本地 H3 出人物镜、裁素材、渲染卡片层、两遍响度归一、抽帧机检。当用户要"再做一条同类型的获客片""换个话题再出一条""把这个题材按爆款做出来"时使用。
---

# GEO 剧情片流水线

一条话题卡 → 一条成片。已经出过并验收的样本：`搜品类词出来四家同行`（36.8s / 1080×1920），成片在 `promo-film\template\out\drama_v4_final.mp4`。

## 什么时候用

- 要给佑心宁容（建站/SEO/GEO/AI 客服/小程序）再出一条同风格的获客片
- 手上有一句客户原话、一个抗拒点、一个报价争议，想把它变成 40 秒剧情片
- 要给"出片台"接自动化：话题卡进来，mp4 出去

不适用：纯口播（走 `real-person-hook`）、本地实体店实拍（走 `local-biz-video`）、带货（走 `photoreal-product-ad`）。

## 为什么是剧情不是硬广（别改回去）

旧版把公司放到"连自己都搜不到"的位置，观众记住的是这句话，客户不会为"你很难被找到"买单。现在的设定是**老板自己当客户，搜品类词**，问题落在"品类入口被同行占了"——这是行业问题、竞争问题，不是"你不行"。品牌名全程不被质疑，只在结尾那张结果卡第一行出现一次。

台词五条铁律（`topics.json._rules` 里写死了，改台词必读）：

1. 公司名不出现在前 10 镜，结尾结果卡只出现一次
2. 第一句必须是具体动作或具体数字，不做自我介绍
3. 每句都在回答上一句，不许并列陈述
4. 零技术术语：不写 GEO / SEO / 索引 / 结构化 / 抓取，改说"它读不懂""它不敢念"
5. 结尾 CTA 只给一个动作，且一句话能完成

## 六段流水线

```
话题卡 topics.json
   ↓ 1 build_episode.py   配音 + 算时长 + 写 timeline.ts + 出清单
   ↓ 2 submit_people.ps1  7 段人物镜提交本地 H3（音画联合，口型由音频生成）
   ↓ 3 crop_clips.ps1     每段裁到「音频+0.15s」，话音落下即切
   ↓ 4 render_episode.ps1 Remotion 渲染 11 镜 + 两遍 loudnorm + 抽帧
   ↓ 5 qa_check.py        时长/响度/切点亮度 机检
   ↓ 6 交付               FileBatchUpload → 聊天窗口直发
```

命令（Python 只用这个解释器）：

```powershell
$py='F:\AI漫剧生产线\工具\py311\python.exe'
$sk='F:\cc\products\ai-legion-skills\skills\geo-drama-pipeline'

& $py "$sk\scripts\build_episode.py" --list
& $py "$sk\scripts\build_episode.py" --topic price          # 1
pwsh -File "$sk\scripts\submit_people.ps1" -Slug price      # 2
pwsh -File "$sk\scripts\crop_clips.ps1"    -Slug price      # 3
pwsh -File "$sk\scripts\render_episode.ps1" -Slug price     # 4
& $py "$sk\scripts\qa_check.py" --file "F:\cc\products\ai-legion-skills\skills\promo-film\template\out\price-final.mp4" --timeline "$sk\_work\price\timeline.ts"  # 5
```

第 2 步是唯一慢的：单段 4 分钟左右，7 段串行约 25-30 分钟。可以 `-Only 1,2,3` 分批提交。

## 话题池（当前 7 条，1 条已出片）

| slug | 题材 | 客户抗拒点 |
|---|---|---|
| geo1 | 搜品类词，出来四家同行 | 客户只搜"哪家好" |
| price | 客户拿别人报价单压价 | 看不出差在哪，只能比价 |
| ai-replace | 客户问 AI 会不会取代你们 | 怕钱白花 |
| local | 搜本地服务出来的全是外地大平台 | 本地优势没被看见 |
| homework | 客户做功课，搜到的全是别人写的 | 经验没写出去 |
| no-inquiry | 网站做完一年没人问 | 做完就交差 |
| monthly | 客户想把年费改成按月付 | 怕三个月没变化 |

加新话题：复制 `topics.json` 里任意一条，改 `slug / title / lines（必须 7 句）/ 四张卡`，然后跑第 1 步即可。不需要改任何组件代码——卡片层已经数据驱动。

## 版式（改版面前先读这段）

- 画布 1080×1920 / 30fps。人物区 1080×1240，`objectFit: cover`，所以**源图必须是 768 方图**。
- 台词条 top 1318、字号 54；潜台词 top 1440、字号 26（这两行曾经叠过，动字号要重抽帧）。
- 台词入画 1 帧内完成（`spring(f-1, damping 26, mass .5)`），潜台词 6→16 帧。**别把延迟调回 8 帧**，那会让每个切点有 0.27 秒空屏，看起来"拼凑"。
- 进度条 `SHOTS.length` 段（原来写死 11，12 镜的话题会出现 `12/11`），序号同用 `SHOTS.length`；进度条与序号底距 **330px**，CTA 出现时两者隐藏。
- **底部安全区 360px**（保守值）：进度条/序号/潜台词/结尾文案一律不低于底距 300px，CTA 底边不低于 360px（`top 1420 + height 132 = 1552`，距底 368）。依据：抖音/TikTok 竖屏底部 300–484px 被自己的文案、音乐条、进度条、导航覆盖，官方无 spec，四家第三方测量取最保守值（来源见 `legion-git-learning/SOURCES.md` §安全区）。
- 卡片：手机 812×880 / top 440；体检单 880×1010 / top 400；天数屏"第 N 天"并排 + 三件事居中。

## 坑（都是实测踩出来的）

1. **8190 会卡死**。判据：队列 running 超过 20 分钟无新文件、GPU 100%、free < 600MiB，且 `/interrupt`、`queue delete` 都无效。处置：`Stop-Process` 掉监听 28432，再用
   `F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\.venv\Scripts\python.exe main.py --listen 0.0.0.0 --port 8190` 后台重启（45 秒后 `/system_stats` 返回 200）。**重启会清空整个队列**，包括别人的任务。
2. **H3 会自己烧字幕**。n7 首版底部出现一条乱码中文字幕。提示词必须写死 `No subtitles, no on-screen text, no captions, no watermark, clean frame.`，出片后必抽尾帧核对。
3. **H3 会在音频结束后继续动嘴**。素材必须裁到"音频 + 0.15~0.18s"，镜头长度 = 裁剪后长度，切在话音落下处。
4. **H3 音轨必须丢**。audio VAE 重建后与原声相关性约 -0.017，人对不上。声音一律用 edge-tts 那条。
5. **提示词必须锁机位**：`locked-off static camera, no zoom, no push-in, no dolly`，否则会自己推镜，跟相邻镜头接不上。
6. `submit_h3.py --port` 默认 8190；`F:\Comfy-Desktop\启动ComfyUI-H3.bat` 里写的是 8188（当前没跑），别被误导。
7. 渲染必须显式 `--browser-executable='C:\Program Files\Google\Chrome\Application\chrome.exe'`，否则 Remotion 找浏览器会挂。
8. 音色固定：陈 `zh-CN-YunjianNeural`（rate -4%、pitch -3Hz）、林 `zh-CN-XiaoyiNeural`（rate -2%、pitch +2Hz）。**不要用 TTS 播音腔的默认参数**，用户明确否过。
9. **同一台机上有两个 ComfyUI 实例会互相抢显存**。实测：8188（pid 52792）与 8190 同时常驻，8190 的 H3 会永久卡在 `0/8 Model Initializing`（TE 要 14.9GB + 主模型 20GB staged，free 只剩 1GB）。判据是**日志不再往前走**，不是看 GPU 利用率。处置：`POST /interrupt` + `POST /queue {"delete":[...]}` 清空，确认 `nvidia-smi` free ≥ 3GB，再**先只提交 n1**，看到进度条动起来再提交其余。别盲目重启，重启会清整个队列。
10. **PowerShell 双引号里 `$mi:measured_TP` 会被当成 drive 限定变量**（`$mi:...` 解析成变量名 `mi:measured_TP`），loudnorm 第二遍直接报 `Unable to parse "measured_I" option value "=====false"`。必须写 `${mi}:measured_TP=${mtp}`。脚本里已改，别改回去。
11. `pwsh -File script.ps1 -Only 2,3` 会把 `2,3` 作为一个字符串传入，`[int[]]$Only` 绑定会失败并**静默跳过整轮**（只打出最后的 [OK]）。脚本已把 `-Only` 改成字符串按逗号拆。判断“到底提交了没有”要看 `/queue` 的 pending 数，不看脚本回显。
12. 响度归一两遍后峰值常落在 -1.45 dBTP（比 -1.5 高 0.05），补一条 `-af volume=-0.12dB -c:v copy` 重封装即可到 -1.55 左右，画面不重编码。
13. CTA 已数据驱动：话题卡最后一句写 `ctaText` / `ctaSub`（`build_episode.py` 会写进 shot）。`topics.json` 里每条都已按自己的关键词填好（体检/报价/相信/地址/清单/哪句/节点），别再回到写死的「体检」。

## 验收线

- 片长 36-40s，1080×1920，有音轨
- 响度 -15 LUFS ±1，峰值 ≤ -1.5 dBTP
- 每个切点 +3 帧、+10 帧两处抽样亮度 > 8（人物镜不该是黑屏）
- 抽帧看三件事：台词无缺帧、潜台词不压台词、人物口型与音频同起同落
- 人物镜抽尾帧确认无烧入字幕
- **竖屏安全区（硬约束）**：所有承载信息的元素距底 ≥300px、距右 ≥140px、距顶 ≥160px。渲染后抽一帧人物镜 + 一帧结尾卡人眼核对：进度条、序号、潜台词、CTA、结尾文案没压进底部危险区。实测值（`safe_f700` / `safe_f1080`）已落在这条线内。
- **头动过闸（硬约束）**：每段 H3 素材跑 `scripts/check_head.py <mp4>`，横移/纵移超过**脸宽 6%** 判 FAIL，必须调提示词重出（提示词里必须写 `head held still, no nodding, no shaking, no head tilt`，软性描述等于没约束）。判据来源：legion4 `3a908f9`；实测我们 ai-replace 素材已到 5.88% 脸宽，贴线。
- **画面零 AI 字样（硬约束）**：画面里不放「内容由 AI 生成」「AI 生成」「AIGC」任何水印、角标、片头字、片尾字。合规标识走**抖音发布页的 AIGC 声明开关**，不烧进画面。渲染后自检：`Grep` 扫 `template\src` 下全部 `.tsx/.ts`，命中 `AI生成|AI 生成|内容由|AIGC|生成内容` 即判不合格；再抽首帧/末帧人眼确认。理由：画面烧字既暴露批量生产、又占画面，且平台只认发布页声明。

## 已知限制

- 人物镜同一角色只有 4 张定妆图（陈低头/陈抬头/林低头/林抬头），第 2、4、6 句用的是同一张林图，靠 H3 的口型和微动区分，长时间看会略"同一个人同一个坐姿"。要更高变化就得补定妆图。
- 卡片是竖屏 UI 风格，不适合放真实截图（会糊）。要放真的搜索截图得改成图片卡。
- 话题池里 6 条只有台词和卡片，**人物镜还没出**，跑第 2 步才会变成成片。
