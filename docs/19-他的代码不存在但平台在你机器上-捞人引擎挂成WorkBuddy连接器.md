# 19 「他的代码」不存在，但他用的平台装在你机器上：把捞人引擎挂成 WorkBuddy 的 MCP

> 触发：用户看完 docs/18 后追问「那 他的代码可以用啊」。
> 结论：他没有公开代码；他用的是腾讯 WorkBuddy 平台现场搭的，卖的是私信里的工作台。而 **WorkBuddy 客户端在本机已经装着、正在跑**（`WorkBuddy-app` 多进程 + `workbuddy-cua`），`%USERPROFILE%\.workbuddy\skills` 已有 247 个技能、`mcp.json` 已挂着一个 stdio MCP 服务。所以正确做法不是抄他，而是把我们跑通的引擎挂到他用的平台上。

## 1 先纠正三个事实

| 说法 | 事实 |
|---|---|
| 「他把代码给了」 | 没有。口播原话只到「想看一看这个工作台的，评论区打个获客」——引流私信，没有仓库、没有安装包、没有文档。 |
| 「他做了一套系统」 | 他做的是 WorkBuddy 里的 Skill/对话式工作台（腾讯 2026-03 公测的 AI Agent 桌面客户端，兼容 OpenClaw Skills，已接 5000+ 技能，支持 MCP 自定义连接器）。 |
| 「所以得自己造」 | 不用。WorkBuddy 免费、本机已装、支持自定义 MCP 连接器——我们的引擎可以直接变成它的能力。 |

出处：`https://www.workbuddy.cn/llms.txt`（Skills 生态/OpenClaw 兼容）、`https://www.workbuddy.ai/docs/zh/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Connector`（自定义 MCP 连接器）、`https://open.workbuddy.cn/docs/skill`（技能目录结构）。

## 2 本机现状（实测）

- 进程：`WorkBuddy-app` 6 个 + `workbuddy-cua` 2 个 + `CodeBuddy` 12 个，全部在跑。
- `C:\Users\李宜晋\.workbuddy\` 下有 `skills`(247)、`plugins`、`mcp.json`、`connectors\`、`mcp-tool-list.json`。
- `mcp.json` 原本已挂 `agent-bridge`（stdio + 本机 node），说明 WorkBuddy 认 stdio MCP 这条路。

## 3 本轮做了什么

新增 `legion\huoke_mcp.js`——零依赖 MCP stdio 服务，5 个工具：

| 工具 | 作用 |
|---|---|
| `list_industry_packs` | 列行业包（赛道=一个 JSON，换赛道不改代码） |
| `start_harvest` | 建任务 + 后台跑 `collect_pack.js`（抖音搜索→进评论区滚动采→按包筛） |
| `ingest_harvest` | 入线索库 `c_leads`，按包三级词表判 A/B，打行业标签 |
| `task_progress` | 查 `c_tasks`（状态/阶段/A/B 数） |
| `list_leads` | 查线索（昵称/原话/等级/地区/是否已私信） |

注册：`~\.workbuddy\mcp.json` 增加 `huoke`（备份 `mcp.json.bak_20261209`，`agent-bridge` 原样保留）。

## 4 验证（本地 stdio 直跑，非推测）

initialize / tools/list / 三个 tools/call 全部返回真实数据：

- `list_industry_packs` → `jiaju｜家居 / 家具（商家端）｜客户：家具厂、全屋定制门店…｜可卖：官网/小程序商城/AI客服/线上获客工作台`
- `list_leads(tier=A)` → 三条真实 A 级线索（含原话「能帮我建一个吗？」「靠谱吗？求推荐」）
- `task_progress` → `#6 捞人日跑 12-09｜部分完成｜采集｜私信8条全成功…`

## 5 在 WorkBuddy 里怎么用

1. 重启 WorkBuddy（mcp.json 改动要重载才生效）。
2. 左侧「专家·技能·连接器 → 连接器」，应看到 `huoke`。
3. 对话直接说：**「帮我用 jiaju 包捞一轮家居商家线索，max_videos 2」** → 它调 `start_harvest`；3-8 分钟后说「入库」→ 调 `ingest_harvest`；再说「把 A 级给我看」→ 调 `list_leads`。

这就是贤哥视频里那五步的真身：一句话说需求 → 自动建任务 → 搜索 → 筛需求 → 线索带原话。区别是**引擎是我们自己的**（判级、私信、回写、门禁、台账全在里面），不依赖他的私域。

## 6 商业化口径（这是"能用"的最大价值）

对家居商家卖的不是"一套软件"，而是：

- 形态：免费 WorkBuddy 客户端 + 我们的 `huoke` MCP 连接器 + 一个行业包；
- 交付：帮他配行业包（关键词/筛选词/意向词/地域）+ 线索台；
- 边界：我们只做线索与工作台，不承诺询盘数、不承诺排名（与规则文件口径一致）。

## 7 限制

- WorkBuddy 未重启前，`huoke` 不会出现在连接器列表（本机 6+2 个进程正在跑，我没替你重启）。
- 小红书仍是断的（9224 无 profile），「某音+某书」只通一半。
- `start_harvest` 依赖 Edge CDP 9223 登录态（佑心宁容 44613067789）；Edge 关了或掉登录就采不到。
- 判级精度仍受字符串词表限制（docs/18 已量化：同行言论会漏进 A/B）。
