---
name: douyin-account-audit
description: 抖音拆解与行业对标。单号版：输入主页链接/作品链接/v.douyin 短链，抓作品与评论、批量转写口播、拆爆款结构、提炼金句与评论需求，产出账号拆解报告（Markdown + HTML）。行业版：只给一个行业（装企/建材家居/美业/教培/餐饮/汽修/农资），AI 自己上网找对标账号（360 搜索索引 + 主页核验，免登录），聚合出「行业爆款公式 + 选题清单 + 可直接开拍的制作单」。当用户要"拆对标账号""这个行业该怎么拍""找选题""做二创脚本""看评论区需求"时使用。不用于发视频、投放、私信群发。
---

# douyin-account-audit · 抖音账号拆解

把「一个抖音号」变成「一份能直接用来做选题和写脚本的报告」。全流程本地跑，不依赖第三方付费 API。

## 什么时候用

- 「帮我看下这个号为什么火」——给主页链接或某条作品链接。
- 「找选题 / 出二创脚本」——先拆对标号，再迁移到自己账号。
- 「评论区的人到底想要什么」——需要评论样本时开 `--comments`。

不用于：发布、投放、涨粉、批量私信、抓私域联系方式。

## 输入契约（实测过的边界）

| 输入 | 支持 | 说明 |
|---|---|---|
| 主页链接 `douyin.com/user/MS4w...` | ✅ | 免登录可读，最稳 |
| 作品链接 `douyin.com/video/<id>` | ✅ | 脚本从作品页作者区读作者链接，再跳主页 |
| 短链 `v.douyin.com/xxx` | ✅ | 先跟随跳转再解析 |
| 抖音号（纯数字/字母 ID） | ❌ | `douyin.com/user/<抖音号>` 免登录只返回空壳页；必须让用户给主页分享链接 |

主页分享链接的取法：抖音 App → 进目标主页 → 右上角分享 → 复制链接。

## 一条命令跑完（推荐）

```powershell
cd F:\cc\products\ai-legion-skills\skills\douyin-account-audit
powershell -ExecutionPolicy Bypass -File .\run_audit.ps1 `
  -Link "https://v.douyin.com/xxx/" -Name "a_yu" -Want 6 -Comments 2 -PerVideo 100
```

采集 → 转写 → 分析 → HTML 四步串起来，最后打印 `REPORT: ...\report\report.html`。
要带观点层，加 `-Notes <notes.md>`；观点层文件按 `## 标题 / - 列表` 写，脚本会原样嵌进第五节。

**运行环境（重要）**：本机同时装了 `playwright` 和 `sherpa-onnx` 的解释器是
`F:\AI漫剧生产线\工具\py311\python.exe`（`E:\py311`、`F:\cc\vp\asr_venv` 都没有 playwright）。
ASR 模型在 `%USERPROFILE%\.cache\zm-talk-visual\asr`（SenseVoice int8 + silero_vad），缺模型会直接报错。

## 行业版：按行业出「制作包」（2026-12-05 新增）

单号拆解只回答「这个号为什么火」；行业版回答「我们这个行业该怎么拍」。输入从「一个主页链接」变成「一个行业 + 3–5 个同行链接」。

```powershell
cd F:\cc\products\ai-legion-skills\skills\douyin-account-audit
powershell -ExecutionPolicy Bypass -File .\run_industry.ps1 -Industry 装企 `
  -Accounts @("https://v.douyin.com/AAA/","https://v.douyin.com/BBB/") `
  -Out C:\Users\李宜晋\Doubao\chats\<日期>\<会话> -Want 6 -Comments 2 `
  -Notes <人工判断.md>
```

产物：`<行业>行业_爆款拆解与制作包.md` + 同名 `.html` + `industry_data.json`。

行业档案在同目录 `industries.json`（装企 / 建材家居 / 美业 / 教培 / 餐饮 / 汽修 / 农资 / 通用），字段：`core_pain`（客户脑子里那三件事）、`hook_material`（能直接用的钩子素材）、`topics`（按决策顺序的母题）、`forbidden`（行业禁忌）、`cta`（承接链路）、`checklist`（指向 `local-biz-video/industries/*.md`，不复制内容）。加行业只加档案，不改脚本。

### 自动找号（2026-12-05 新增，免登录）

不用用户给链接，AI 自己上网找对标账号：

```powershell
cd F:\cc\products\ai-legion-skills\skills\douyin-account-audit
powershell -ExecutionPolicy Bypass -File .\run_industry.ps1 -Industry 装企 -AutoDiscover 5 `
  -Out C:\Users\李宜晋\Doubao\chats\<日期>\<会话>
```

链路：`dy_discover.py` 用 360 搜索（`so.com`）按行业词（取 `industries.json` 的 `aliases`）+ 后缀「抖音号/抖音/达人」翻 2 页，抓索引里的 `douyin.com/user/<sec_uid>` 主页链接 → 逐个打开主页核验昵称/粉丝/获赞/抖音号/属地/简介 + 拦 `aweme/post` 取作品标题 → 相关度打分过滤 → 输出 `_发现\候选账号清单.md` + `discovered.json`，再喂给采集。

打分口径（可调）：昵称含行业词 +40；仅简介含 +15；含「工长/师傅/老板/设计师/施工/工地/工程/装饰/翻新/公司」+20；名字就是「装修/装修公司/装饰公司」这类通用号 −35；作品标题行业词命中率 ×30。默认 `--min-fans 500`、`--max-fans 300000`（大号/媒体号不作本地对标）、`--min-score 45`。

### 对标账号从哪来（免登录的硬边界）

- 抖音搜索页免登录是登录墙，**不能按行业关键词搜号**；`douyin.com/user/<抖音号>` 也不可解析。
- 话题页（`/hashtag/<id>`）同样需要登录：`challenge/aweme` 返回 0 字节，页面只剩页脚。
- 可行路径：① **360 搜索索引**里的抖音主页链接（自动，本 skill 已内置）；② 公众号/官网/行业文章里的 `v.douyin.com/xxx` 短链；③ 扫码登录过的 `--profile-dir` 打开搜索页补号（最稳但需一次人工扫码）。
- 别把「行业榜」当对标：蝉妈妈/飞瓜的家具建材榜是带货号，不是内容号，结构学不到东西。

### 行业版质量门

- 爆款必须标发布年月；点赞前三全早于 6 个月时，报告要写明「历史爆款、结构可能失效」。
- 行业结论必须落到「可核对的东西」：价格、平米、工期、故障现象，不能只写"讲干货"。
- 制作单要能当天开拍：钩子、展开三步、收尾承接、验收四条，缺一条不算成品。

## 三步分开跑

```powershell
$S = "F:\cc\products\ai-legion-skills\skills\douyin-account-audit\scripts"

# 1) 采集：作品清单 + 头部评论 + 头部视频（默认 headless，读本机 Chrome）
python $S\dy_collect.py "https://www.douyin.com/user/MS4w..." `
  --out F:\cc\products\_work\dy_audit\<账号> --want 6 --comments 3 --comments-per-video 100

# 2) 转写：videos 目录 → asr（带时间点的句子）
python $S\dy_asr.py F:\cc\products\_work\dy_audit\<账号>\videos F:\cc\products\_work\dy_audit\<账号>\asr

# 3) 出报告：结构化数据 + Markdown 初稿
python $S\dy_analyze.py --work F:\cc\products\_work\dy_audit\<账号> `
  --out F:\cc\products\_work\dy_audit\<账号>\report --top 3

# 4)（可选）HTML 报告：scripts 里未内置渲染脚本，按需自写单文件 HTML，
#    或直接看 report.md。数据用 report_data.json，观点层另写 notes。
```

> 注意：早期版本文档写过 `dy_report_html.py`，该脚本已不在 `scripts/` 里，别照着跑。

产物：

```
<work>/account.json          账号资料 + 作品列表（含 play_addr、互动数据、comments）
<work>/videos/<aweme_id>.mp4 头部视频（按点赞取前 want 条）
<work>/asr/<aweme_id>/sentences.json   [{"start","end","text"}]
<report>/report_data.json     结构化数据（账号、作品、评论分类、选题）
<report>/report.md            报告初稿（可读，但观点层建议人工/模型再写一遍）
<report>/comments.txt         去重后的评论原声（选题会用到）
```

## 参数要点

- `--want N`：下载并转写的条数，按点赞取头部。6 条足够做结构归纳，12 条更稳但耗时翻倍。
- `--comments N` / `--comments-per-video M`：抓评论的前 N 条作品、每条目标 M 条。实测单条能翻到 50–100 条（未登录上限附近）。
- `--profile-dir`：浏览器登录态目录，默认 `%USERPROFILE%\.cache\douyin-audit\profile`。扫码登录一次，之后评论更深、抖音号搜索可用。
- `--show`：弹窗看抓取过程，排障用。

## 实现要点（改代码前必读）

1. **主页解析**：作品页 `[data-e2e="user-info"] a[href*="/user/"]` 里有作者链接，`eval_on_selector` 读 href 比 click 可靠（页面被登录层遮挡时 click 会 15s 超时）。
2. **作品清单**：主页滚动 14 轮，拦 `aweme/v1/web/aweme/post/` 的 JSON，`norm_aweme()` 归一化。
3. **评论分页**：页面首屏只发 `count=5`，但拿到的 URL 带 `a_bogus` 签名；用 `page.evaluate(fetch)` 复用该 URL 改 `count=50&cursor=N`，服务端接受，于是能翻页。
4. **视频下载**：`yt-dlp` 现在要求登录态，会报 "Fresh cookies needed"。改用接口给的 `play_addr` 直链 + `Cookie` + `Referer: https://www.douyin.com/`，实测 200 / video/mp4。
5. **转写**：SenseVoice int8 + Silero VAD（模型在 `%USERPROFILE%\.cache\zm-talk-visual\asr`）；VAD 合并出的长段会被强制切成 ≤6s 小块，否则一句话 40 秒、拿不到时间点。
6. **同音字**：`金剧→金句`、`口薄→口播`、`金据→金句`，在 `dy_analyze.FIX` 里补。

## 必做校验：时间衰减、低赞真需求、收藏率（2026-12-05 实测踩坑后新增）

**一、爆款要看年份，不能只看点赞。**

`dy_analyze` 默认按点赞降序取头部，会把多年前的老爆款当成"现行结构"来学。

实测反例：富达森木业（8,143 粉 / 203 条作品），点赞前三 3,784 / 1,534 / 1,340，**全部发布于 2023-06~07**；2026 年新发 17 条最高 213 赞、中位 138。按头部学结构，学到的是两年前的流量逻辑。

交付前必跑：

```python
for w in sorted(works, key=lambda x: -x['digg'])[:3]:
    print(datetime.fromtimestamp(w['create_time']).strftime('%Y-%m'), w['digg'])
```

判定：头部 3 条全部早于 6 个月 → 标「历史爆款，现行结构已失效」，改按**近 90 天作品**的最高值/中位数判断真实水位，并另找一个近 90 天有爆款的同类号做结构样本。报告中每个爆款都要标年份，禁止只写点赞数。

**二、真买家在低赞评论里，不在高赞里。**

高赞评论多为情绪、同行质疑、求职、讨薪；真买家提问常在 0–8 赞。

实测对照：
- 富达森 3,784 赞作品的评论：`[27赞]欠我的工钱什么时候给`、`[25赞]这个音乐一响就知道是成功人士`、`[9赞]现在投这回本都难`；采购类只有 `多少钱一张`、`可以发个色卡？`（0–1 赞）。
- 烟树 1,843 赞作品的评论：`[8赞]我柜体岭南木色海洋板、柜门艾格欧松板、百隆铰链，这种配置怎么样`、`[1赞]兔宝宝850/平米 红棉花890 帮我看下哪个合适`（含预算 / 配置 / 地域）。

规则：提问类评论**不按点赞排**，改按「是否含预算数字 / 品牌规格 / 地域 / 对比请求」排；报告单列「低赞真需求」，与高赞情绪分开。

**三、收藏率比点赞更能预测出单。**

收藏率 = `collect / digg`。实测：富达森 117/3,784 = 3.1%；烟树 2,118/1,843 = 115%（收藏比点赞还多）。

- 收藏率 > 30% → 决策型内容，容易带量尺/询价；
- 收藏率 < 10% → 基本是情绪流量，赞再多也不出单。

报告必须同时给 点赞 / 收藏 / 收藏率 / 转发 四项。

## 报告质量门（交付前自查）

- 每条拆解必须**有原文、有时间点、有点评（优点/风险）**，不能只给结论。
- 评论结论必须能指到具体原声与点赞数；分类占比要写清样本口径（原始条数 / 去重条数）。
- 选题必须带「评论依据」和「48h 验证指标」，否则是空话。
- 二创脚本里的**数字位必须来自真实实测**，不许沿用对标账号的数据。
- 爆款必须标发布年月；头部爆款全早于 6 个月时，必须写明「结构已失效」并另找近期样本。
- 必须给收藏率；只有点赞没有收藏率，不足以判断这条能不能出单。
- 报告初稿是规则生成的，观点层（为什么爆、怎么迁移）要人工/模型重写一遍再交付。

## 已知限制（都实测过，不要重复踩）

- `.ps1` 一律存成 **UTF-8 with BOM**：无 BOM 时 Windows PowerShell 5.1 按 ANSI 解码，`F:\AI漫剧生产线` 这类中文路径会变乱码，报 python not found。
- `report_data.json` 字段名：作品是 `digg/comment/collect/share/duration`，账号是 `follower/liked/profile_url`；不要按 `digg_count` 之类去取，取不到会静默变 0。
- 报告渲染可用 `chrome --headless=new --screenshot` 截图自检，确认版式没崩再交付。
- 未登录状态下，作品详情页整页几乎不发 `aweme/v1/web/*` 请求，`aweme/detail` 拦不到。
- 分享页 SSR 取不到作者（`window._ROUTER_DATA.video_layout` 为 null）。
- 搜索页免登录是登录墙，`search?type=user` 不可用。
- 评论深度受登录态限制；粉丝数/抖音号来自主页 DOM 正则，个别账号取不到就显示"未公开"。

## 出处

首次落地：2026-12-05，样本「会偷懒的程序员阿语」（ai_coder_wang，9,332 粉）——19 条作品、250 条评论、6 条完整转写，报告见 `C:\Users\李宜晋\Doubao\chats\2026-10-27\new-chat\会偷懒的程序员阿语_账号拆解报告.html`。
