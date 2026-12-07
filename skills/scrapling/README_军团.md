# Scrapling（官方 Agent Skill · v0.5.3）

来源：https://github.com/D4Vinci/Scrapling 官方 `agent-skill/Scrapling-Skill.zip`（作者自建，非第三方改写）。
本目录 = 官方包 + 军团补充说明 + 一个可直接跑的采集脚本。

## 一句话
抓网页、抓站点、抓需要过 Cloudflare 的页面，一套 Python 库搞定：解析器会「自适应」——页面改结构后能自动重新定位元素；抓取器带隐身浏览器；爬虫框架支持并发、暂停续跑、代理轮换。

## 装（一次）
```powershell
F:\AI漫剧生产线\工具\py311\python.exe -m pip install "scrapling[fetchers,ai]"
F:\AI漫剧生产线\工具\py311\python.exe -m scrapling install   # 只在要用浏览器抓取时才需要
```

⚠️ **别把 `[ai]` 装进共享 py311 之外的裸环境**：`scrapling[ai]` 要求 `mcp>=2`，而 `goofish-cli` 要求 `mcp<2`，同装会互相拆台。本机处理：装完 `[ai]` 后回退 `pip install "mcp<2"`，`scrapling` 核心与 CLI 仍可用，MCP 服务单独建 venv 跑。

⚠️ **中文路径坑（本机实测）**：`curl_cffi` 读 `F:\AI漫剧生产线\...\certifi\cacert.pem` 会报 `curl: (77) error adding trust anchors`。解法：证书拷到纯英文路径，设环境变量
```powershell
$env:CURL_CA_BUNDLE = "C:\ProgramData\certs\cacert.pem"
```
已在 `scripts/scrape.py` 内自动处理，直接跑脚本不用手动设。

## 军团四条线能怎么用
- **行业官网（富阳/杭州中小企业）**：批量抓同行官网的栏目结构、服务清单、案例数、页面数，反推「这行客户到底关心什么」→ 直接变成你给客户看的方案骨架和内容选题。
- **外贸独立站/出海**：抓目标市场同类站的产品分类、价格区间、卖点句式（用于自己写文案的参考，不照搬），以及 Google 索引里的行业词，喂给站点内容矩阵。
- **网站/软件/小程序**：抓竞品 SaaS 的功能页、定价页结构（只做结构对标，不抄文案），用来定自己的套餐分层与页面信息层级。
- **AI 本地化服务商**：把客户现有官网整站抓成 Markdown，直接当知识库语料做 RAG demo——「先把你官网变成能问答的知识库」是最有说服力的开场。

## 用法（两条路）
1. **不写代码**（命令行直接出文件，后缀决定格式）：
```powershell
scrapling extract get "https://example.com" out.md --ai-targeted
scrapling extract fetch "https://被保护的站.com" out.md --ai-targeted --solve-cloudflare
```
`--ai-targeted` 必带：防提示词注入 + 浏览器模式自动屏蔽广告省 token。

2. **写代码**（本目录 `scripts/scrape.py`，参数化批量抓）：
```powershell
F:\AI漫剧生产线\工具\py311\python.exe scripts\scrape.py --url https://quotes.toscrape.com/ --css ".quote .text::text" --out out.jsonl
```

## 合规红线（官方 Guardrails，军团照抄）
- 只抓你有权访问的内容；遵守 robots.txt 与站点条款（爬虫里 `robots_txt_obey = True`）。
- 大批量抓要加延迟（`download_delay`）或开 `autothrottle_enabled`，别把人站打挂。
- 不绕付费墙、不绕登录授权。
- **不抓个人隐私/敏感数据**；抓到客户名单只做业务分析，不转卖、不群发。
- 抓来的内容只做「结构与情报参考」，文案必须自己写，别整段照搬（侵权 + 被判重复内容）。

## 已知限制
- 浏览器抓取（`fetch`/`StealthyFetcher`）要先 `scrapling install` 下浏览器，约几百 MB；纯 HTTP 抓取不需要。
- 抖音/小红书这类强登录 + 强风控平台，Scrapling 不是最优解（本军团已有 CDP + 现成脚本），别拿它硬碰。
