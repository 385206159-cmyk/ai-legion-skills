# Skills 清单（`skills/` 14 个）

入口统一 `SKILL.md`；注册表 `registry.json`；工作纲要 `CORE.md`；智能体入口 `AGENTS.md`。

## A. 正在服役（视频生产线主干）

| Skill | 干什么 | 状态 |
|---|---|---|
| `geo-drama-pipeline` | **本项目主生产线**。话题 JSON → 配音 → H3 出人物 → 裁剪 → Remotion 渲染 → 质检 → 批量。含 `cast.json` 6 人人物库、`topics.json` / `topics_v3.json` 话题池、6 个脚本 | 已跑通，出 4 条成片 |
| `h3-digital-human` | H3 数字人配方：768 方图、锁机位、弃音轨、话尾裁剪、提交脚本 `submit_h3.py`、五轨电平与专业化清单 | 在用（被 pipeline 调用） |
| `promo-film` | 电影感宣传片能力库：124 张镜头配方卡、BGM 拍点、逐帧验收；内含 Remotion 模板工程 `template/`（composition `DramaAd`），本项目所有成片由它渲染 | 在用（模板工程=渲染底座） |
| `biz-video-viral` | 本地实体/工厂题材的爆款化闸门：客户诉求点 → 爆款骨架 → 文案卡 → 验收，再交出片链 | 在用（出片前过闸） |
| `real-person-hook` | 老板本人站镜头前 30~45 秒的结构（钩子/痛点/方案/动作）+ 表演与拍摄指令卡（景别/机位/焦段/光位/色温/收音/首帧） | **下一步要用**（12-06 转真人实拍） |
| `local-biz-video` | 本地实体短视频纪律：AI 生成图不得作实力证据、第一人称口播不用 TTS、主画面必须实拍 | 在用（纪律层） |
| `douyin-account-audit` | 抖音账号/行业拆解：抓作品与评论、批量转写口播、拆爆款结构、出 HTML 报告（`dy_collect.py` / `dy_asr.py` / `dy_analyze.py` / `dy_industry.py` / `dy_report_html.py`） | 已用过（对标阶段） |
| `codecut-studio` | 代码可视化剪辑台（一个工程一个文件夹，`video.json` 即事实源，改 JSON 即改片） | 备用（复杂图形类片子） |
| `zm-film-produce` | 逐梦 AI 剪辑三件套（zm / zm-promo-freedom / zm-talk-visual）的出片流程封装 | 备用（另一条剪辑线） |
| `hyperframes-video` | HTML 动画出片（脚本 JSON → 9:16 HTML → 渲 MP4），适合不露脸口播/图表/后台演示 | 备用（评估过未用） |
| `dh-explainer` | 数字人科普片（一张照片讲一段知识，多段拼接+字幕） | 备用（科普路线已停） |

## B. 能力生产与工具

| Skill | 干什么 | 状态 |
|---|---|---|
| `capability-producer` | 判断一个需求该做成提示词/Skill/工作流/工作台，并落成可运行交付物。**新能力入库前必读** | 在用 |
| `doubao-cli-official` | 装/验活字节官方 `@bytedance/doubao-cli`，本地扫码台自动换码登录 | 备用 |
| `anti-ai-slop` | 去 AI 味的规则集（台词/文案层），与 `doubao-human-signal` 配合 | 在用（台词） |

## C. 依赖关系

```
geo-drama-pipeline
 ├─ 配音        edge-tts + cast.json
 ├─ 人物视频    h3-digital-human → ComfyUI 8190
 ├─ 渲染        promo-film/template（Remotion）
 ├─ 纪律        biz-video-viral / local-biz-video / anti-ai-slop
 └─ 对标        douyin-account-audit
real-person-hook  → 下一步真人实拍（独立，不依赖 H3）
```

## D. 新增 skill 的规矩

1. 先读 `capability-producer`，按它的形态选择（提示词/Skill/工作流/工作台）。
2. 落到 `skills/<name>/SKILL.md`，必须含：触发条件、步骤、参数、坑清单、验收线。
3. 更新 `registry.json` 与 `CAPABILITIES.md`，`registry.json` 里的 `read_when` / `keywords` 要写全，否则检索不到。
4. 同步到本地技能目录：`C:\Users\李宜晋\Doubao\skills\<name>`（`robocopy /MIR /XD _work`）。
