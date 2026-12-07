---
name: marketing-engine
description: "卖点与成交逻辑层：出视频/图片/文案/私信话术前，先把「卖给谁、他原话怎么说、凭什么信、为什么现在买、有异议怎么答」想清楚。含客户语言挖掘(VOC)、角度与钩子工厂、报价与套餐结构、异议与成交话术、页面与漏斗转化诊断、投放合规预检。触发词：钩子、角度、卖点、怎么让人买、转化差、异议、嫌贵、报价结构、私信怎么回、落地页、详情页、广告合规、限流词。"
metadata:
  version: 1.0.0
  upstream:
    - coreyhaines31/marketingskills (MIT, 64.8k stars)
    - robpalmer99/claude-code-copywriting-skills (CC-BY-4.0, 8 skills)
---

# Marketing Engine（销售逻辑层）

军团不缺"能出片"，缺的是"片子为什么能让人掏钱"。这套技能补的就是这一层：**客户语言 → 角度钩子 → 卖点排序 → 异议与成交 → 漏斗诊断 → 合规过闸**。

出片、出图、写文案、回私信，任何一步只要涉及"让人买"，先读本文件，再按路由表读对应子技能。

## 与现有军团技能的分工（别越界）

| 层 | 谁负责 | 说明 |
|---|---|---|
| 制作层 | `promo-film` / `zm-film-produce` / `codecut-studio` / `hyperframes-video` / `h3-digital-human` / `vibe-motion-remotion` | 画面、动效、配音、成片规格。**只解决"好不好看"** |
| 成交剧本层 | **本技能** | 钩子、卖点、证据、异议、报价结构。**解决"为什么买"** |
| 题材闸门 | `local-biz-video` / `biz-video-viral` / `real-person-hook` | 本地实体/工厂题材的四道闸；它们的"客户诉求点"可用本技能的 VOC 与异议库喂料 |
| 竞品拆解 | `douyin-account-audit` | 拆同行爆款结构；拆出的钩子类型交给本技能打分与复用 |
| 去 AI 味 | `anti-ai-slop` + 军团文案规范 | 界面/文案的腔调清理 |

**硬规则：制作层出片前，必须先有本技能产出的「一句钩子 + 三条卖点 + 一条证据」**。否则片子再精致也只是漂亮空镜。

## 路由表（按任务读对应子目录）

### 1. 不知道客户到底在想什么 → 挖原话
- `upstream/marketingskills/customer-research/` — 评论、问答、贴吧、同行私信截图里的原话怎么挖；JTBD、persona；什么结论能下、什么不能下（防止拿三条评论编成"客户都说"）。
- `upstream/direct-response/angle-finder/references/voc-sources.md` — VOC 来源清单（中文场景自己替换成抖音评论/小红书笔记/知乎/1688 询盘）。

### 2. 要出角度/钩子 → 角度工厂
- `upstream/direct-response/angle-finder/` — 从客户原话 + 跨域研究产出 20–26 张**打分角度卡**（每条带 hook、支撑理由、适配人群、风险）。这是全套里对短视频最值钱的一个。
- `upstream/marketingskills/ad-creative/` — 批量创意与"哪条该杀、哪条该放量"的判据。
- `upstream/direct-response/ad-copy/` — 8 种钩子写法；前 125 字符当 headline；UGC 口播脚本结构。

### 3. 要出图/海报/主图 → 文案与画面当一个创意单元
- `upstream/direct-response/static-ad/` — copy + image brief 同源同钩子，再生成"锁变量矩阵"（一次只改一个变量，赢的那版才可归因）。`references/hook-to-visual-patterns.md` 是钩子→画面的对应表。
- `upstream/marketingskills/image/` — 营销图路径选择（生成/实拍/改图）与优化。
- 落地到我们的生产线：`static-ad` 出的 brief 直接交给 `image_gen`/ComfyUI，文案交给封面与标题字规范。

### 4. 要出视频脚本 → 钩子三段 + 逐镜头
- `upstream/direct-response/funnel-teardown/` — 逐镜头拆一条视频广告（钩子/证明/报价/CTA 各在第几秒），再复刻结构。
- `upstream/marketingskills/video/` — 视频营销的结构与渠道适配。
- `upstream/direct-response/direct-response-copy/` — Schwartz/Halbert/Ogilvy 框架；VSL 与口播稿的推进节奏。
- 落地到我们的生产线：脚本 → `real-person-hook`（真人出镜）/ `h3-digital-human`（数字人）/ `local-biz-video`（本地实体）。

### 5. 要报价、套餐、涨价 → offer 与定价结构
- `upstream/marketingskills/offers/` — offer 五要素（结果、时限、风险逆转、赠品、稀缺），决定"卖什么"而不是"多少钱"。
- `upstream/marketingskills/pricing/` — 三档结构、锚点、降级路径（客户嫌贵时给"减配不降价"的路径）。
- `upstream/marketingskills/marketing-psychology/` — 价格锚定、损失厌恶、社会证明的用法与滥用边界。

### 6. 客户嫌贵/说要考虑/要联系方式 → 异议与成交
- `upstream/marketingskills/sales-enablement/` — 异议文档（objection doc）、一页纸、demo 脚本、talk track、battle card。**这是我们私信话术与"聊到能落地"的标准件来源。**
- `upstream/marketingskills/revops/` — 线索分层与跟进节奏（谁先跟、跟几次、什么时候放）。
- `upstream/marketingskills/prospecting/` — 主动找线索的判据（我们"捞人"链路的上游）。
- `upstream/direct-response/copychief/` — 把已写好的话术逐行审、给具体改写（不是"再优化一下"）。

### 7. 页面/详情页不出单 → 转化诊断
- `upstream/marketingskills/cro/` — 逐区块查：首屏是否一句话说清"给谁、解决什么、下一步"；表单阻力；证明位置。
- `upstream/direct-response/landing-page-copy/` 与 `upstream/direct-response/funnel-teardown/` — 桥页与漏斗逐页拆，标出" congruency 断裂"（广告说 A、落地页说 B）。

### 8. 要投/要发，怕限流封号 → 合规预检
- `upstream/direct-response/compliance-checker/` — 九点检查 + 触发词替换（`references/trigger-words.md`）。原版针对 Meta/Google/TikTok/YouTube/ClickBank；**抖音/小红书/视频号用它的"检查结构"，触发词表按国内平台规则另建**（本项目维护在 `references/cn-platform-rules.md`）。
- `upstream/marketingskills/ads/` — 投放结构与预算逻辑（国内投流只取结构，不套平台参数）。

### 9. 要有节奏地做，不是想到哪做到哪
- `upstream/marketingskills/marketing-plan/` — 目标、渠道、内容配比、里程碑。
- `upstream/marketingskills/marketing-loops/` — 可循环的获客回路（内容→私信→成交→复购→转介绍）。
- `upstream/marketingskills/reverse-engineer-marketing/` — 拆任意同行的增长打法，给可抄的 play。
- `upstream/marketingskills/competitor-profiling/` — 竞品带日期的档案（报价、宣称、动作）。

## 最小工作流（出任何一条片/图/文案前跑一遍）

1. **读上下文**：`.agents/product-marketing.md`（我们的四条业务线、ICP、口径、案例白名单、禁语）。没有就先建。
2. **定一句钩子**：`angle-finder` 出 8–12 个角度 → 打分 → 留 1 个做主线，另 2 个做变体。
3. **配三条卖点 + 一条证据**：卖点按"他的痛 → 我们的做法 → 可验证的结果"写；证据只能用白名单（设备厂、管件厂、外贸独立站）。
4. **过合规闸**：`compliance-checker` 结构 + 国内平台触发词表。
5. **交制作层**：把钩子、三条卖点、证据、CTA 写成脚本卡，再交给对应制作技能。
6. **出片后回填**：实际数据（完播、私信数、成交）写回 `references/learnings.md`；一个月后同题材复用。

## 我们的红线（覆盖 上游技能里的通用建议）

- **私信不报总价、不发手机号/微信号/二维码**；对方要加微信 → 「聊到能落地再给联系方式」。
- 价格只走书面单；对外的口子只有"官网 6800 起、标准站 1.28 万含 5 栏目、小程序 3000 起、工期 7–12 个工作日"。
- **不编案例、不编客户名、不编数据**。vendor 里那些"编一个客户故事"的写法一律不用。
- 不承诺排名、不承诺询盘数、不承诺"包上线包收录"。
- 只在业务号（佑心宁容 44613067789）用这套话术；个人号只做内容。

## 参考文件

- `references/business-context.md` — 我们自己的产品营销上下文（各子技能共用的"事实底座"）。
- `references/cn-platform-rules.md` — 国内平台（抖音/小红书/视频号）发布与话术红线、触发词表。
- `references/learnings.md` — 已验证有效的钩子/异议/成交话的沉淀（按日期追加）。
- `NOTICE.md` — 上游来源与授权（MIT / CC-BY-4.0）。
