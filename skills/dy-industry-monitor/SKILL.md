---
name: dy-industry-monitor
description: 抖音行业爆款监控：按一组关键词只读采集站内搜索结果，解析点赞/发布时长/作者，筛出"过千赞且 7 天内"的爆款，归档成日报并推到飞书。用于行业选题、竞品动态、内容风向的每日跟踪（建站/独立站、跨境、AI 科普等业务线）。
---

# 抖音行业爆款监控（dy-industry-monitor）

一句话：**给一组关键词，每天出一张「近 7 天爆款榜」，并推到飞书。**

只读采集。不改账号、不发作品、不发私信、不点关注。

## 什么时候用

- 需要"这个行业最近什么内容在爆"的日更/周更数据（选题、对标、竞品账号观察）。
- 已有自己的对标列表，想补充站内搜索面的增量。
- 业务线里"竞品监控 / 关键词新内容库"这类需求。

不要用于：抓评论、抓私信、抓单个账号主页全量作品（那是另一条链）、需要登录才能看的私域数据。

## 前置条件（缺一个就跑不动）

| 条件 | 说明 |
|---|---|
| Edge 已登录目标抖音号 | 用独立 user-data-dir，不能和用户日常浏览器共用（会互相踢） |
| CDP 端口 9223 | `keep_edge_9223.ps1` 会按 profile 拉起 Edge 并占住端口 |
| Node | `F:\cc\products\_dsh_home\tools\node-v22.23.2-win-x64\node.exe` |
| Python | `F:\AI漫剧生产线\工具\py311\python.exe` |
| playwright-core | 只装在 `F:\cc\products\_dsh_home\worker\node_modules`，脚本要在该目录下跑 |
| lark-cli | 路径见 `references/lark-push.md`，需已完成用户授权 |

## 跑法

```powershell
# 线1 默认（做网站/外贸建站/独立站/建站SaaS）
powershell -NoProfile -File F:\cc\products\ai-legion-skills\skills\dy-industry-monitor\scripts\run_monitor.ps1

# 换行业（关键词决定题材，Topic 只影响日报标题；Slug 决定归档文件名，多条线互不覆盖）
powershell -NoProfile -Command "& 'F:\...\run_monitor.ps1' -Topic '跨境独立站' -Slug line4 -Kws '跨境电商','独立站','TikTok小店'"
```

退出码：`0` 有数据并已推送；`2` CDP 拉不起来；`3` 采到太少（抖音没返回结果，已保留上一次有效榜单，未推送）。

输出：
- `F:\cc\products\_dsh_home\out\hot_build.md` / `.json`（最新有效榜单）
- `out\daily\line1_<yyyyMMdd>.md`（日报归档）
- `out\line1_log.txt`（每次运行一行结果）

## 三个必须知道的坑

1. **时间判定只能看卡片文本最后一行。** 标题里出现"今天的视频我将…""3天前我就说过"会把 age 判错，爆款数虚高。`parse_hot.py` 的 `age_days()` 已改成只认末行时间戳，别改回去。
2. **连续采集会被风控。** 同一账号短时间连跑多次，搜索结果会不渲染（页面只剩页头页脚，四词全 0 条）。`kw_collect.js` 里已有"0 条时先冷却再抓一次"的重试，但**同一小时内别跑第三遍**；要补数据就换关键词或用热榜面。
3. **零结果不许覆盖好数据。** 解析结果先写 `out\tmp\`，行数 < 10 就 exit 3 并保留上一次 `hot_build.md`。历史上吃过这个亏：一次空跑把当天日报覆盖成空表。

## 飞书推送

内容走 stdin（`--markdown -`），不能用 `--markdown @F:\...`（CLI 有路径白名单，F 盘会被拒）。细节见 `references/lark-push.md`。

## 复用映射（五条业务线）

| 线 | 用法 | 状态 |
|---|---|---|
| 1 建站/独立站监控 | 默认四词，每天 8:05 定时 | 已跑通 |
| 2 数字人脚本池 | 换成 `AI工具`,`AI效率`,`数字人` 等词，产出的榜单直接当选题池；脚本结构还要人工/AI 拆 | 采集可用，拆解待接 |
| 4 跨境独立站 | 换 `跨境电商`,`独立站运营`,`TikTok小店`；平台面应加 TikTok/YouTube（本 skill 只覆盖抖音） | 抖音面可用 |
| 5 合规监控 | 换 `跨境合规`,`支付合规`,`隐私政策`；本 skill 只能给"行业在聊什么"，**不能替代法规核对** | 只作线索 |

## 已知边界

- 只覆盖抖音站内搜索，不含热榜、推荐流、TikTok、YouTube。
- 点赞数是页面展示值（含"万/亿"缩写），不是精确计数。
- 不做账号维度画像；要"某账号最近发了什么"另走主页抓取链。
- 评论、私信、粉丝画像都没有，也不打算加（合规风险）。
