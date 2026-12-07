# Skills 清单（`skills/` 17 个）

入口统一 `SKILL.md`；注册表 `registry.json`；工作纲要 `CORE.md`；智能体入口 `AGENTS.md`。2026-12-07 军团7 实盘：`skills\` 下 17 个目录，均有一级 `SKILL.md`。

## A. 视频生产线主干

| Skill | 干什么 | 状态 |
|---|---|---|
| `geo-drama-pipeline` | **国内主线**：话题 JSON → edge-tts 配音 → H3 出人物 → 裁剪 → Remotion 卡片层 → loudnorm → qa → 批量。含 6 人 `cast.json`、`topics_v3.json`、6 个脚本 | 已跑通，出 5 条成片 |
| `h3-digital-human` | H3 数字人配方：768 方图、锁机位、弃音轨、话尾裁剪、`submit_h3.py`、五轨电平与验收清单 | 在用（被 pipeline / 英语系列开场调用） |
| `promo-film` | 电影感宣传片能力库：124 张镜头卡、BGM 拍点、逐帧验收；内含 Remotion 模板 `template/`（composition `DramaAd`），所有剧情片由它渲染 | 在用（渲染底座） |
| `biz-video-viral` | 本地实体/工厂题材四道闸：客户诉求点 → 爆款骨架 → 文案卡 → 验收，再交出片链 | 在用（出片前过闸） |
| `local-biz-video` | 本地实体短视频纪律：AI 图不得作实力证据、第一人称口播不用 TTS、主画面必须实拍 | 在用（纪律层） |
| `real-person-hook` | 真人出镜 30~45 秒：营销结构 + 表演 + 拍摄指令卡（景别/机位/焦段/光位/色温/收音/首帧）+ 可机检验收 | **下一步主线**（转真人实拍） |
| `codecut-studio` | **海外主线**：代码可视化剪辑台，一工程一文件夹、`video.json` 唯一事实源，build→render 出 1080×1920；版本快照/撤销、双工程并行、异步渲染 | 在用，已出 4 集 8 支 |
| `hyperframes-video` | 脚本 JSON → 9:16 HTML 时间轴 → 确定性 MP4；CodeCut 的底层渲染引擎 | 在用（被 codecut 调用） |
| `vibe-motion-remotion` | 代码渲染动效 B 面：界面演示、排名进度、地球航线、作品墙、logo 动效、扫光金句，1080×1920 透明片段 | 已接入并实测三条业务动效 |
| `zm-film-produce` | 逐梦三件套（zm / zm-promo-freedom / zm-talk-visual）出片流程封装 | 备用（另一条剪辑线） |
| `dh-explainer` | 数字人科普片（一张照片讲一段知识，多段拼接+字幕） | 备用（科普路线已停） |
| `douyin-account-audit` | 抖音账号/行业拆解：抓作品与评论、批量转写、拆爆款、出 HTML 报告（`dy_collect/dy_asr/dy_analyze/dy_industry/dy_report_html`） | 已用过（对标阶段） |

## B. 能力生产与经验闭环

| Skill | 干什么 | 状态 |
|---|---|---|
| `capability-producer` | 判断需求该做成提示词/Skill/工作流/工作台，并落成可运行交付物。**新能力入库前必读** | 在用（常驻核心） |
| `legion-git-learning` | 判定/落地层：读军团成员提交正文，按「可落到物/有出处/可验证」挑 ≤8 条真落地并 commit | 在用（常驻核心） |
| `legion-git-experience` | 机械层：扫全军团提交 → 归集 → 归纳军规 → 产出每人一份反馈，可脚本重跑 | 在用（已实测） |
| `anti-ai-slop` | 页面/海报/落地页「不像 AI 做的」硬规则 + `sloplint` 体检（Hallmark Floor 16 条） | 在用（版式环节） |
| `doubao-cli-official` | 装/验活官方 `@bytedance/doubao-cli`，本地常驻扫码台自动换码登录 | 备用 |

## C. 依赖关系

```
geo-drama-pipeline（国内）
 ├─ 配音        edge-tts + cast.json
 ├─ 人物视频    h3-digital-human → ComfyUI 8190
 ├─ 渲染        promo-film/template（Remotion）
 ├─ 纪律        biz-video-viral / local-biz-video / anti-ai-slop
 └─ 对标        douyin-account-audit

codecut-studio（海外）
 ├─ 渲染引擎    hyperframes-video（runtime 在 _dsh_home\tools\hyperframes）
 ├─ 开场        h3-digital-human（既有 H3 片段）
 └─ 旁白        edge-tts（en-US-AriaNeural）

real-person-hook  → 下一步真人实拍（独立，不依赖 H3）
vibe-motion-remotion → 口播片 B 面动效（node + Remotion 本地渲染）
```

## D. 新增 skill 的规矩

1. 先读 `capability-producer`，按它的形态选择（提示词/Skill/工作流/工作台）。
2. 落到 `skills/<name>/SKILL.md`，必须含：触发条件、步骤、参数、坑清单、验收线。
3. 更新 `registry.json` 与 `CAPABILITIES.md`；`registry.json` 的 `read_when` / `keywords` 要写全，否则检索不到。
4. 同步到本地技能目录：`C:\Users\李宜晋\Doubao\skills\<name>`（`robocopy /MIR /XD _work`）。

> 军团7 注：截至本次盘点，`registry.json` 只登记了 10 个，缺 7 个（`anti-ai-slop` / `biz-video-viral` / `codecut-studio` / `geo-drama-pipeline` / `legion-git-experience` / `real-person-hook` / `vibe-motion-remotion`）。本次已补齐到 17 个，见仓库根 `registry.json`。
