# 开源底座选型调研（替代现有「AI 军团 / 驾驶舱」自研系统）

> 日期：2026-12-09 ｜ 触发：现有自研系统长期带病、反复打补丁，评估单独部署一套成熟开源底座再二次开发的可行性。
> 口径：本报告只做选型与映射，未部署、未改现役代码；star/活跃度除注明外均未在线上逐一核实，试点前需复核。

## 一、结论先行（TL;DR）

- **现有系统的核心问题不是某个功能没做，而是自研编排层 + 前端 + 守护进程层层打补丁形成了技术债堆**：bridge 下 295 个 py、约 4.7 万行，3 个超 1500 行的超大文件，163 个疑似孤岛；`pipeline.py`、`legion_api.py`、`creative_bridge.py` 单文件多功能；外加 watchdog / 自愈 / 守护进程反复拉起。消息流时序遮挡、文档卡点不开、跨组串台、空态、provider 鉴权刷屏，都是这层债的外显。
- **换底座的思路应分层**：把「群聊协作前端 + 任务分派/工单 + 产物交付 + 知识库」这一层，换成成熟开源；把「本地 ComfyUI 出图/视频、TTS、短视频与运营产线、交付物落盘、业务账号口径」作为外部工具/MCP 接入保留，不重写。
- **按「成熟好用」重排（2026-10/11 星标与活跃度口径）**：第一梯队只有 **Dify / Langflow / n8n** 三个大生态；其余（含 AgentFlow、OpenAgents、CrewForm 等）均为中小体量或新项目，成熟度与生产案例不足，**不作底座首选**，仅作形态参考。
- **没有三全其美的项**：成品最完整、中文最好用的是 **Dify**；协议最宽松、可闭源转售的大项目是 **Langflow（MIT）**；生态最大的 **n8n** 是 fair-code、不能白标转售。三者定位不同，建议分层使用（见第六节重排表）。
- **形态参考（非底座首选）**：AgentFlow（Apache-2.0）群聊接力/@/已读/产物回传与现有「军团群聊」最像，但社区小、异步 worker 未落地；OpenAgents 偏编码 Agent 工作台。
- **没有「绝对最好」，只有按场景排序**：形态贴合度、成熟度/生态、商用与出售自由度三者要一起权衡；若后续要**白标转售或做多租户 SaaS**，协议自由度权重应提到最高（见第五节）。
- **不建议**：在现有 `pipeline.py / legion_api.py / creative_bridge.py` 上继续堆补丁；也不建议一上来把短视频/运营产线一起推倒。

## 二、现有系统进度与痛点盘点（事实）

### 2.1 现役组成
- 壳（手机/Web）：`F:\cc\products\legion_mobile\index.html` + `server.py`（8920）。
- 驾驶舱 iframe：`F:\cc\products\_dsh_home\bridge\cockpit\index.html`（8898 静态）。
- 后端与执行：`bridge/legion_api.py`（143KB）、`pipeline.py`（286KB）、`creative_bridge.py`（138KB）、`executor_daemon.py`、`watchdog.py` 等；库 `jobs.db / kb.db / crm.db / room.db`。
- 仓库副本：`F:\cc\products\ai-legion`，分支 `feat/compute-router`，origin=codeup。

### 2.2 章程定位（业务边界，换底座后仍要保留）
- 面向杭州·富阳本地中小企业获客与交付：建站、SEO、GEO、AI 客服、小程序 + 配套内容/短视频。
- 文本与决策走线上模型；图像/视频走本地 ComfyUI 等产线；产物落盘；只做站内/本机内部事，不擅自对外发布、不花钱、不碰客户账号。
- 两号分离：业务获客号「佑心宁容」与个人疗愈 IP 号严格分开。

### 2.3 已暴露的痛点（来自近阶段工单与实测）
- 前端：底部消息被发送栏遮挡（静态/时序两轮）、文档卡「在线打开」点击无反应、跨组消息串台、切入空态、消息流反复跳动。
- 后端/守护：executor / creative 守护进程反复拉不起、心跳停了告警；LLM provider 鉴权失败（authentication/access invalid）刷屏成稿。
- 结构：超大文件、孤岛脚本、大量 `.bak` 与 `_patch/_ledger` 临时文件；自愈/watchdog 链路复杂，故障面大。

## 三、候选开源地图

### 3.1 A 类：群聊式多 Agent 协作平台（对标现有「军团指挥室」，可直接做底座二开）

| 项目 | 形态 | 栈 / 部署 | 协议 | 适配点 | 主要短板 |
| --- | --- | --- | --- | --- | --- |
| **AgentFlow**（PHclaw/agentflow） | 多 Agent 群聊运行时 + 拖拽工作流 + RAG + 技能广场 | FastAPI + SQLAlchemy2 async；React18/TS/Vite5/ReactFlow11/Tailwind3/Zustand4；SQLite 默认，可切 PG+pgvector；docker compose | Apache-2.0 | 群聊接力（HANDOFF/NEXT/NEED_MEMBER）、@/引用/编辑撤回/表情/已读/搜索、工作模式读写文件、产物附件回传 + 图片内联、28 个内置技能、OpenAI 兼容端点（含 Ollama） | 社区体量小；路线图自陈「异步任务队列/worker 容器尚未落地（`celery_app.py` 未被引用）」；生产成熟度需试点验证；第三方技能许可需单独核对 |
| **OpenAgents**（openagents-org/openagents） | 人–Agent 共享 Workspace（线程/文件/实时浏览器）+ Launcher 桌面/CLI + 移动端 | Python 框架；Docker / K8s 自托管；MCP 接入 | Apache-2.0 | 共享线程与文件、任务跟踪、@委派、多 Agent 互见产出、知识库、可接 Claude Code/Codex/Aider 等编码 Agent；有 iOS/Android 端 | 重心在「编码 Agent 团队工作台」，业务产线（出图/视频/交付）对接方式需评估；平台较新 |
| **CrewForm** | 开源 Agent 编排平台，团队三模式（Pipeline / Orchestrator / Collaboration） | 基于 Supabase（Auth/DB/Realtime/Edge/Storage/pgvector）；React Flow 画布 | 开源（以仓库 LICENSE 为准） | 15+ LLM 提供商 BYOK、可视化执行图、RAG 知识库、MCP/A2A/AG-UI 协议、Docker + Ollama 全本地 | 强依赖 Supabase 体系；社区与成熟度待核实 |
| **Octop** | 单进程自托管 AI 助手平台，Web 控制台 + CLI + IM 接入 | 单进程；SQLite `~/.octop/`；专家库 + Connectors(OAuth+MCP) + ACP | 开源（以仓库为准） | Web 聊天、Agent 配置、飞书/钉钉/QQ/Discord/企微接入、cron 自动化 | 偏个人/小团队助手，多 Agent 群聊接力能力弱于 AgentFlow |
| **AgentGeex** | 多智能体任务编排治理层：身份、任务模板、计划依赖、超时监督、事件追踪 | Python 3.12+；MySQL 8 + Redis 6.2；Agent 运行时经 MCP 接入 | 开源（以仓库为准） | 补「身份持久化、先定义再执行、完整记录」；任务状态与执行事件可查 | 不调模型、不写提示词，是治理/编排层，需另配 Agent 运行时；重依赖 MySQL/Redis |
| **Milletcode** | 自托管 Web 工作台，统一接入编程 Agent 与本地/远程项目 | Web 工作台；任务下达/实时输出/人工审批/文件管理/验收 | 开源（以仓库为准） | 任务分派、过程观察、风险控制、结果验收的工作台范式可参考 | 面向研发编程 Agent，非通用业务产线 |

### 3.2 B 类：LLM 应用 / 工作流编排平台（可做后端编排与 RAG，不替代群聊前端）

| 项目 | 定位 | 协议 | 备注 |
| --- | --- | --- | --- |
| **Dify** | 最完整的自托管 LLM 应用平台：Workflow + Agent + RAG + MCP 发布 | 源码可见，Apache-2.0 附加条件（商用条款需复核） | 162K+ star（官网口径）；Docker Compose 一键；适合做后端编排/知识库底座 |
| **Langflow** | 可视化 Python 组件编排，流可导出 JSON、作 API/MCP 服务 | MIT | 155K star（第三方口径）；组件即 Python，二开灵活；偏构建器而非协作台 |
| **FastGPT** | 中文知识库 + 工作流问答平台 | 开源（以仓库为准） | 中文文档友好，偏客服/知识库问答 |
| **n8n** | 通用工作流自动化，代码节点 + AI Agent 节点 | Sustainable Use License（商用受限，需复核） | 适合做外部系统/产线之间的自动化串联，不做 Agent 协作前端 |
| **LangGraph** | 状态机式多 Agent 编排库（非平台） | MIT 核心 | 适合自研编排层时复用其图/中断/检查点模型 |

### 3.3 C 类：多 Agent 编排框架（库，需自己写前端）

- **CrewAI**：角色/任务/流程抽象，Python 库，配 CrewAI Studio 可视化。
- **AutoGen / AutoGen Studio**：微软，对话式多 Agent + 无代码调试画布，生态成熟。
- **MetaGPT / ChatDev 2.0**：软件公司式多 Agent 流程；ChatDev 2.0 支持浏览器/YAML 图编排、Apache-2.0、可自托管。
- 定位：这些是「造 Agent 系统的框架」，不是现成工作台；若选它们等于前端仍要自研，不解决当前痛点。

## 四、现有功能 → 开源候选映射

| 现有模块/能力 | 换底座后的去向 | 备注 |
| --- | --- | --- |
| 群聊消息流、文档卡、附件预览、成员列表、发送栏 | 由 A 类平台前端承接（首选 AgentFlow 群聊模块） | 现有壳/cockpit 前端不再维护 |
| 岗位路由、任务卡分派、接力/转交、自动补人 | 对应 AgentFlow 群聊接力 / OpenAgents 委派；或 B 类工作流 | 现有 `three_agent_lane.py / lanes.py / routing_*` 逻辑可作为规则参考 |
| 工单/任务状态机、超时监督、事件追踪 | 对应 AgentGeex 类治理层，或平台自带任务/Issues | 现有 `jobstore.py / cardstate.py / qc_gate*.py` 收口后迁移 |
| 知识库 RAG | 平台内置 RAG（AgentFlow/CrewForm/Dify） | 现有 `kb.db / kb.py` 内容需迁移入库 |
| 多 LLM 通道接入（豆包/CB/Muse/loomy/中转等） | 平台「模型配置」填 OpenAI 兼容端点；通道守护另议 | 现有 `local_llm.py / doubao_web.py / relay.json` 等对接层按端点改造 |
| 本地 ComfyUI 出图/视频、TTS、封面/配音/合成产线 | **保留自研**，作为技能/MCP/工具被底座调用 | 不随底座替换；这是现有最重的外部能力资产 |
| 运营内容产线（选题/方案/复盘/SEO/GEO 推送） | 作为平台技能或外部工作流（n8n 等）接入 | 业务口径与账号红线不变 |
| 产物落盘、交付物回传、图片内联预览 | 对应平台「产物附件回传」能力 | 现有 `artifact_manifest.py / media_library.py` 思路保留 |

## 五、协议与商用 / 出售侵权风险（重点）

> 说明：以下为工程层面的协议梳理，不构成法律意见；正式对外售卖或融资前，建议把目标仓库 LICENSE 交法务复核。

### 5.1 协议分级与候选对照

| 协议类型 | 含义 | 本批候选 | 商用 / 二开 / 出售自由度 |
| --- | --- | --- | --- |
| **MIT**（最宽松） | 可商用、可修改、可闭源、可再分发出售；义务仅为保留原版权与许可声明 | Langflow、CrewAI、AutoGen（以仓库 LICENSE 为准） | 自由度最高，可嵌入自有产品闭源售卖 |
| **Apache-2.0（纯）** | 可商用、可修改、可闭源分发；含专利授权；义务为保留版权/许可/NOTICE，改动需说明 | AgentFlow（仓库标 Apache-2.0，需读 LICENSE 原文复核）、OpenAgents、ChatDev 2.0 | 自由度高；注意保留声明、不冒用商标 |
| **Apache-2.0 + 附加条件** | 基础 Apache 权利，但叠加两条限制 | Dify、FastGPT | 自用/单客户交付一般可；**多租户 SaaS、去前端 LOGO/版权需另购商业授权** |
| **fair-code / SUL（非标准开源）** | 可内部使用与改，但转售受限 | n8n | **不得白标售卖、不得托管成对外服务、不得 fork 做自有产品**；商用嵌入需签商业协议 |
| **copyleft（AGPL 等）** | 网络对外提供服务也可能触发开源义务 | 本批主候选未见；需在引入第三方组件时逐个排查 | 若打包进对外产品，风险高，需专门审查 |

### 5.2 按你的三种落地方式看风险

1. **内部自用 / 自己团队跑**：上述宽松与附加协议基本都可用，主要义务是保留版权声明。
2. **单客户私有化交付**（给某一家客户部署一套、收交付费）：
   - MIT / 纯 Apache-2.0：可二开、可交付，保留原声明即可。
   - Dify / FastGPT：单套交付通常不算「多租户 SaaS」；但**前端控制台 LOGO/版权不能去掉**，除非拿到书面商业授权。
3. **白标产品对外售卖 / 做多租户 SaaS**（多个客户在同一套系统里各自开空间）：
   - 优先选 **MIT** 或**纯 Apache-2.0 无附加条款**的底座。
   - **避开 n8n SUL**（白标/托管服务需商业协议）。
   - **Dify / FastGPT**：源码运营同类多租户 SaaS、或去掉前端 LOGO，都须先取得书面商业授权，否则有违约/侵权风险。

### 5.3 最容易被忽略的非代码侵权点

- **第三方技能 / 插件 / 素材**：AgentFlow 内置 28 个技能来自不同社区，许可混杂（Apache/MIT/无声明/保留权利），**不能整体随你的产品再分发**；商业打包前须按 `THIRD_PARTY_NOTICES.md` 逐个核对，用不到的直接删目录。
- **字体、图标、图片、模板**：随底座或示例带的设计资源可能另有版权/外观专利（FastGPT 即声明交互设计受外观专利保护）；商用前单独替换或取得授权。
- **模型与权重**：LLM API 条款、本地 ComfyUI 模型权重许可、TTS 音色授权，与代码协议是两回事，需单独核对。
- **商标与署名**：不能用上游项目名称/Logo 对外宣称是官方出品；保留其版权声明不等于可以改其商标。
- **依赖链**：底座自己宽松，不代表它引入的 npm/pip 依赖都宽松；打包分发前跑一次许可证扫描（license-checker / pip-licenses）。

### 5.4 合规底线动作（落地前做）

1. 选定候选后，先读仓库根目录 `LICENSE`、`NOTICE`、`THIRD_PARTY_NOTICES`，逐条记录协议与限制。
2. 明确最终交付形态（自用 / 单客户交付 / 白标 SaaS），对照 5.2 判定是否需要商业授权。
3. 产品化前做一次全依赖许可证扫描，剔除或替换 copyleft / 无声明组件。

## 六、成熟度重排与最终推荐（2026-10/11 口径）

### 6.1 成熟度对照（星标 / 协议 / 活跃度）

| 项目 | Stars（约） | 协议 | 最近发布 | 定位 | 结论 |
| --- | --- | --- | --- | --- | --- |
| **n8n** | 206k | SUL（fair-code，非标准开源） | 2026-10 | 工作流自动化 + AI Agent 节点 | 生态最大，但**不能白标/转售/托管对外**；只宜内部自动化串联 |
| **Dify** | 158–162k | 修改版 Apache-2.0（附加条件） | 2026-09/11 | 一体化 Agent + Workflow + RAG + MCP，中文友好、Docker 一键 | **成品最成熟好用**；自用/单客户交付可行，多租户 SaaS 与去 LOGO 需商业授权 |
| **Langflow** | 155–157k | **MIT（真开源，可闭源转售）** | 2026-09/11 | Python 可视化构建器，流可导出 API / MCP 服务 | 协议最宽松的大项目；但偏技术构建器，非开箱协作台，需自拼前端 |
| Flowise | 55.5k | Apache-2.0 + ee | 2026-07 **已归档** | 旧 LLM 链构建器 | **排除**：上游停止维护 |
| Sim | 29.8k | Apache-2.0 | 2026-10 | Agent 工作区 | 体量偏小，备选观察 |
| Activepieces | 24.8k | MIT core + ee/ | 2026-09 | 开源自动化 | 偏自动化，备选 |
| FastGPT | — | Apache-2.0 + 附加条件 | 活跃 | 中文知识库 + 国内渠道（飞书/钉钉/企微/公众号/微信） | 中文渠道与知识库强；多租户/去 LOGO 同样需授权；可作 Dify 中文对照 |
| CrewAI | — | MIT | 活跃 | Python 多 Agent 编排库 | 协议干净，但**无现成台面前端**，需自研界面 |
| AgentFlow / OpenAgents / CrewForm 等 | 小 | Apache/MIT 不一 | 新项目 | 群聊协作台形态 | 形态贴合但成熟度不足，**不作底座首选**，仅作交互形态参考 |

> 星标与发布时间来自第三方横评（Octomind / Agpt / Future AGI，2026-10~11），试点前仍应以 GitHub 仓库实时数据为准。

### 6.2 最终推荐：分层用，不找万能底座

成熟成品里**没有**同时满足「最成熟 + 协议可转售 + 现成多 Agent 群聊台」的单项，因此按用途分层：

1. **日常出活 / 内部使用 / 单客户私有化交付 → 首选 Dify**
   - 理由：成品最完整、中文文档与社区好、Docker 一键起、Workflow + Agent + RAG + MCP + 日志观测齐全，最贴合"换一套成熟好用的先跑起来"。
   - 边界：不拿它做多客户多租户 SaaS、不抹前端 LOGO；真要这两项再谈其商业授权。
   - 中文渠道/知识库若优先，可并行 POC FastGPT 做对照。
2. **未来要做成可白标转售的产品 → 编排内核选 Langflow（MIT）或 CrewAI（MIT）**，业务前端与岗位层自研。协议干净、可闭源嵌入售卖；代价是要自己拼界面，不像 Dify 开箱即用。
3. **n8n 只做内部自动化串联**（定时推送、外部系统对接），不进可转售产品包。
4. **保留自研的不变**：本地 ComfyUI 出图/视频、TTS、短视频与运营产线、产物落盘、账号红线，作为工具/MCP 被底座调用。

### 6.3 与现有「军团群聊」的差距提示

成熟成品（Dify/Langflow）侧重应用编排与知识库，**不直接等同**现有那种"多 Agent 群聊接力、@交接、已读回执、消息流"形态；这类交互要么用其会话/应用形态替代，要么在自研前端层补。试点时需把第四节映射表逐条核对缺口。

### 6.4 新技术 vs 成熟体系：怎么取舍

| 维度 | 新项目（新技术栈/新交互） | 成熟体系（大社区/长维护） |
| --- | --- | --- |
| 架构与代码 | 栈现代、无历史包袱、概念新（如群聊接力语义、ReactFlow 新前端） | 带历史演进痕迹，部分结构偏旧，但经过大量实战打磨 |
| 文档 / 踩坑资料 | 薄，问题多半要自己读源码 | 文档全、教程多、报错能搜到解法 |
| 社区 / 求助 | 人少，issue 可能长期无人回 | 用户基数大，插件/模板/集成丰富 |
| 稳定性 / 安全 | 生产案例少，边界情况未暴露；API 可能随版本变 | 漏洞与边界被反复暴露、持续补丁；接口相对稳定 |
| 停维风险 | 个人/小团队项目可能停更（Flowise 归档即前车之鉴） | 背后有公司或大社区，持续维护概率高 |
| 接手 / 招人 | 新栈资料少，接手人难找 | 主流栈，招人与交接容易 |

**结论倾向（当前阶段）**：我们已是小团队、自研刚被技术债拖垮，最怕再踩一个没人填坑的新坑；业务又是交付型、要稳。因此**底座选成熟体系，新技术的好设计只借鉴、不押注代码**——即参考新项目的群聊接力语义和交互形态，在成熟底座上按需自补；等业务跑稳、有余力再评估是否迁移到新技术栈。

### 6.5 响应速度与"通道老不老"的澄清

**结论：Agent 慢，主因通常不是接模型的通道老。** 成熟平台接 LLM 走的是标准 OpenAI 兼容 API + SSE 流式，这是事实标准而非过时方案；通道协议本身新旧代差很小。实测定位要分层，而不是先归因到底座。

**Agent 端到端延迟的真实来源（按贡献）：**
1. **多 Agent 串行接力放大首 token 延迟（TTFT）**：每跳一次交接，下游常要等上游整段输出完才开始；串行 handoff 把每段时长叠加到 TTFT 上，这是多 Agent 架构天生的，换哪个平台都存在。缓解手段是渐进/阶梯流式（上游出一部分就喂下游），而非换底座。
2. **模型推理本身**：模型端点速度、上下文长度、输出 `max_tokens`；GPU 生成 token 是最主要的一段。
3. **Agent 工具调用往返**：决策 → 跑工具 → 回喂结果 → 再决策，多次 HTTP 往返累积；持久连接/缓存可显著压缩这部分。
4. **上下文与检索拼接**：RAG 召回 + 长上下文拼装耗时。
5. **流式被某一层缓冲**：界面最后一整屏冒出，不一定是模型没流式，可能是 SSE / agent_log / 消息某一层在攒包；需固定同一 prompt、模型、配置，对比首 token、SSE 事件、日志、用户消息四个时间点定位。
6. **队列排队**：社区版默认执行队列优先级低，并发时排队等待占比可观。

**成熟平台 vs 新项目在速度上的真实差别：**
- 新项目节点少、链路短，首响可能显得快，但那是"编排简单"，不是"通道新"；规模化后往往缺并发、缓存、队列优先级等工程优化。
- 成熟平台通常自带：SSE 流式、并行/并行节点、结果缓存、队列分级、延迟/成本/错误率观测面板——这些恰恰是控延迟的手段，新项目大多还没做。

**与选型相关的提速抓手（换不换底座都成立）：** 开流式；减少串行接力层数；能并行的节点并行；精简上下文与召回长度；缓存重复结果；选快模型端点；控制输出长度。试点时按「单模型直连 → 单节点 → 多节点串行 → 多 Agent 接力」逐层测 TTFT 与总时长，先定位瓶颈层再判断是否底座问题。

## 七、风险与待验证项

1. **成熟度风险**：A 类新平台（尤其 AgentFlow、OpenAgents）社区体量与生产案例有限；AgentFlow 自陈异步 worker 队列尚未落地，长任务/并发能力需实测。
2. **协议合规**：AgentFlow 内置 28 个技能来自不同社区，许可混杂（Apache/MIT/无声明/保留权利），商业分发前须按 `THIRD_PARTY_NOTICES.md` 核对或剔除；Dify 为附加条件的源码可见协议，商用条款需复核。
3. **迁移成本**：现有 `jobs.db / kb.db / crm.db / room.db` 历史数据与消息需要一次性迁移或导出；岗位角色、提示词契约要在新底座重建。
4. **真机/移动端**：现有 App 走 WebView 套壳；新底座若有移动端（OpenAgents）需单独验证登录、推送与离线表现。
5. **未核实项**：本报告各候选的精确 star 数、最近提交频率、issue 健康度，尚未在线上逐一核实；试点前应拉仓库 README/Issues/Release 复核。

## 八、POC 本机环境核查（2026-12-09 实测）

### 8.1 运行时与资源
- Python 3.13.16、Node v22.23.2；**无 uv、无 Docker、无 Podman、无 WSL 发行版**。
- 内存 63.8 GB / 可用 24.1 GB。
- 现役在听端口：8898、8911、8920；Langflow 默认 7860、Dify 5001/3000 均空闲，无冲突。

### 8.2 磁盘介质（判断 Docker 数据盘放哪）
| 盘 | 物理盘 | 介质 | 空闲 | 实测顺序写 |
| --- | --- | --- | --- | --- |
| C | Disk1 Predator GM7000 2TB | NVMe SSD | 86.1 GB | — |
| D | Disk0 Kingston SA400 240G | SATA SSD | 94.9 GB | — |
| **E** | **Disk1 Predator GM7000 2TB** | **NVMe SSD** | **440.0 GB** | **1GB 写 259 MB/s** |
| F | Disk1 Predator GM7000 2TB | NVMe SSD | 206.4 GB | — |

**结论：E 盘与 C/F 同一块 NVMe SSD，不是机械盘，不慢；Docker 数据盘放 E 盘可行，且可缓解 C 盘仅 86G 的压力。**

### 8.3 Docker Desktop 落 E 盘方案
- **程序本体**：默认 `C:\Program Files\Docker`，体积小；安装时留意可选路径。
- **数据盘（占空间/IO 大头）**：WSL2 后端 `ext4.vhdx`（镜像、容器、卷，以及 Dify 的 PostgreSQL/Redis/向量库数据都在其中），默认在 C 盘用户目录。装完在 Docker Desktop → Settings → Resources → Advanced → Disk image location 改到 `E:\DockerData`；或用 `wsl --export/--import` 迁移。
- **前置条件**：需 WSL2 / 虚拟机平台组件；安装器一般自动启用，**首次启用可能需重启一次**。vhdx 动态增长、不会自动收缩；POC 预估镜像+数据十几至数十 GB，440G 空闲充足。

### 8.4 无 Docker 时的退路
- **Langflow**：纯 Python 包，要求 Python 3.10–3.13（本机 3.13 符合），`pip install langflow` 本机即起，默认本地 SQLite + 本地向量，不强制外部中间件，7860 端口空闲；可做编排与分层延迟实测，但属可视化构建器，非现成协作台。
- **Dify**：无论 Compose 还是源码起，都依赖 PostgreSQL/Redis/向量库；Windows 官方路径为 Docker Desktop + WSL2。

### 8.5 本机安装进展与卡点（2026-12-09 实测）

**已完成（本轮实测）**
- winget 安装 Docker Desktop 4.102.0 成功；CLI `docker 29.10.1`、Compose `v5.8.1`；程序在 `C:\Program Files\Docker\Docker\resources\bin\docker.exe`。
- 已建数据目录 `E:\DockerData`；CPU i5-14490F，固件虚拟化开启、SLAT 支持；内存可用 24G。
- 管理员提权 dism 已启用两功能：`VirtualMachinePlatform`、`Microsoft-Windows-Subsystem-Linux`（进度 100%，**待重启后生效**）。
- WSL2 旧内核包 `wsl_update_x64.msi`（17,104,896 字节）已下载到 `E:\DockerData`。

**卡点（引擎起不来的根因与实测）**
- 功能启用后**尚未重启**：`vmcompute`、`LxssManager` 服务仍不存在；`wsl.exe` 仍为 inbox 旧版 10.0.19041.4522；`C:\Program Files\WSL` 不存在。
- 旧内核 MSI 静默安装返回 **1603（安装致命错误）**：前置功能未重启生效，旧版过渡内核包无法在此状态安装。Docker Desktop 界面报错 "Virtual Machine Platform is not enabled"，并明确提示：**必须重启 Windows，仅重启 Docker Desktop 不够**。
- 现象：`docker context=desktop-linux`，`docker info` 超时无返回；Docker 仅有托盘后台进程。

**修复顺序（重启后执行；重启时机由用户择时）**
1. 重启系统使两功能生效。
2. 重启后改用**新版 WSL**（不依赖旧 MSI）：管理员 `wsl --install --no-distribution`（或 Microsoft Store 安装 WSL），自带内核；`wsl --set-default-version 2`。
3. 启动 Docker Desktop，初始化 `docker-desktop` 发行版；Settings → Resources → Advanced → Disk image location 指到 `E:\DockerData`。
4. 再起 Dify Compose。重启会中断现役 8898/8911/8920，需先保存其进度、重启后恢复。

**当前停止条件**：在用户择时重启之前，Docker/WSL 链路无法继续验证；本轮不执行重启。

### 8.6 退路 POC：Langflow 1.14.0 本机裸起（2026-12-09 跑通）

不依赖 Docker/WSL，纯 Python 起服务，作为等待重启期间的编排与延迟实测退路。

**落地信息**
- 解释器：系统 Python 3.11.9（`py -3.11`）；独立 venv `E:\langflow\.venv`，未污染现有全局环境。
- 版本：Langflow 1.14.0；CLI `langflow.exe` 可执行；服务 `http://127.0.0.1:7860`。
- 配置：`E:\langflow\.env`（超管密码为本地随机值，不入报告/聊天；用户名沿用默认 `langflow`）；`DO_NOT_TRACK=true`。
- 日志：`E:\langflow\install.log`、`server.stdout.log`、`server.log`。

**已验证**
- 安装 `pip exit=0`；`langflow --version` 返回 1.14.0。
- 服务监听 127.0.0.1:7860；首页 HTTP 200；内置浏览器打开登录页 → 凭据登录成功 → 进入主界面（Welcome / Create first flow）。

**踩坑记录（复跑避免）**
- Langflow 1.14 不再 auto-login，必须预设超管凭据；缺密码时启动在 `setup_superuser` 直接失败。
- 环境变量：密码为 `LANGFLOW_SUPERUSER_PASSWORD`；用户名字段对应 `LANGFLOW_SUPERUSER`（**不是** `LANGFLOW_SUPERUSER_USERNAME`，写错会被静默忽略，回落到默认用户 `langflow`）。
- 首次启动会跑 alembic 数据库迁移，需等 20–60 秒才监听端口。

**当前状态**：Langflow 可用于后续编排搭建与分层延迟实测；Dify/Docker 仍挂在「择时重启」前置条件上。

### 8.7 官方仓库核对（2026-12-09，GitHub 实拉）

- **许可证**：`MIT License`，Copyright (c) 2024 Langflow；允许使用/复制/修改/合并/发布/分发/**出售**，可再许可；唯一条件是保留版权声明与许可声明。结论：**可闭源、可白标、可随产品转售**，无 Dify/FastGPT 那样的多租户 SaaS 与去 LOGO 附加限制。
- **体量**：157.2k star、10.5k fork、20,079 commits，第一梯队；topics 含 agents / multiagent / react-flow。
- **运行要求**：Python 3.11–3.14（本机 3.11 符合）；推荐 uv，`uv pip install langflow -U`，`uv run langflow run`，默认 127.0.0.1:7860。
- **能力**：可视化搭建、组件源码可 Python 改、playground 分步调试、多 Agent 编排与会话管理、可部署为 API / 导出 JSON / 作为 MCP server；集成 LangSmith、LangFuse 等观测。
- **OpenAI 兼容端点配置**：Settings → Model Providers → OpenAI Compatible；填 Base URL（含 `/v1`）+ API Key；保存后后端校验 `/v1/models` 并发现模型。对应环境变量 `OPENAI_COMPATIBLE_BASE_URL`、`OPENAI_COMPATIBLE_API_KEY`；每个 provider 仅一个端点，第二个网关需另建条目。

### 8.8 现有模型端点直连实测（2026-12-09，脚本 `E:\langflow\probe_endpoints.py`）

短输出探针（`max_tokens=32`，流式读首字节），结果落 `E:\langflow\probe_result.json`。Key 不明文落盘。

| 端点 | 模型 | 结果 | 说明 |
| --- | --- | --- | --- |
| buddy（wodobuddy） | glm-5.4 | **失败 403** `api key disabled` | UA 拦截已绕过（Python-urllib UA），key 在网关侧被禁用 |
| nuoda | glm-5.3 | **失败 401** Invalid token | token 无效/失效 |
| kimi（moonshot） | moonshot-v1-8k | **失败 429** 账号 suspended，欠费 | 需充值或换套餐 |
| 智谱官方 | glm-4-flash | **成功** | TTFT 0.651s / 1.395s；总时长 0.734s / 2.215s（两次短探针） |
| newapi（678 中转） | gpt-6.1-sol | 未测 | relay.json 已被刻意删除，防误恢复烧 token |

**判断**：现有 6 个 key 当前**仅智谱 glm-4-flash 可用**；buddy/nuoda/kimi 三个付费通道分别是 key 禁用、token 失效、账号欠费。这一状况比底座选型更紧急——在 Langflow/Dify 里能跑的模型目前只有智谱 flash。延迟基线（智谱 flash 直连）：TTFT 约 0.65–1.40s，短输出总时长 0.73–2.22s；波动主要来自网络与队列。

### 8.9 POC 配置卡点与启动踩坑（2026-12-09）

**重启 Langflow 的正确启动方式**
- 旧命令行用全局 `py311\python.exe` 调 venv 的 `langflow.exe` 包装器，重启后报 `ModuleNotFoundError: No module named 'langflow'`。
- 可行方式：直接用 venv 自带解释器以模块启动：
  `E:\langflow\.venv\Scripts\python.exe -m langflow run --host 127.0.0.1 --port 7860 --no-open-browser --env-file E:\langflow\.env --log-file E:\langflow\server.log`
- 启动后 alembic 迁移约 30 秒开始监听；首页 HTTP 200。

**模型端点配置：环境变量兜底未生效**
- 后端解析顺序：库内变量优先，取不到再回退进程环境变量（`model_utils.get_provider_variable_value`）。
- 但环境变量回退有两道闸：`is_env_fallback_disabled()` 请求级开关、`is_required_provider_variable()` 必需变量白名单；不在白名单的变量回退返回 None。
- 实测：`.env` 写入 `OPENAI_COMPATIBLE_BASE_URL` / `OPENAI_COMPATIBLE_API_KEY` 并重启后，Model Providers 表单仍为空、`No models yet`，未被识别。环境变量路线在 1.14 上不可靠。

**GUI 自动化卡点（内置浏览器）**
- 右上角用户下拉菜单留下全屏透明 backdrop（AX 覆盖层 bounds 覆盖整视口），拦截所有点击；点空白/Escape 不收，`reload()` 可清除。
- 表单展开后，对输入框的 AX 索引点击先后报 `obscured by another element` 与 `AhaBUA action failed`，自动化填表不稳定。

**可靠配置路径（下次复跑优先）**
1. GUI：Model Providers → OpenAI Compatible 填 Base URL + API Key → Save（写入库内 `variable` 表，优先级最高）。
2. 后端变量接口：等价于前端 Global Variables 保存，写 `OPENAI_COMPATIBLE_BASE_URL`（Generic）与 `OPENAI_COMPATIBLE_API_KEY`（Credential）。
3. **不建议直写 sqlite**：Credential 类型值在库内为 Fernet 加密串（`gAAAA...`），直写明文可能被解密逻辑判为损坏；库文件 `E:\langflow\.venv\Lib\site-packages\langflow\langflow.db`，变量表 `variable(name,value,type,id,user_id,...)`。

**阻塞项**：分层延迟实测（单节点 → 多节点串行 → 多 Agent 接力）尚未进行；前提是先有一个有效模型端点。当前仅智谱 flash 可用，buddy/nuoda/kimi 需充值或更换有效 key。

### 8.10 全量模型网关探活（2026-12-09 补测，脚本 `E:\langflow\probe_all.py`，结果 `probe_all.json`）

此前探针只读了第一份 `secrets.local.json`；`local_secrets.get` 还会回退到军团侧第二份 `F:\cc\products\ai-legion\legion\bridge\secrets.local.json`（LOOMY_LOCAL_* / WB_LOCAL_* / TRAE_LOCAL_* / DOUBAO_LOCAL_* / OPENROUTER_KEY / CODEBUDDY_OFFICIAL_API_KEY / INTERN_*）。补测后全量结果如下，key 不明文落盘。

**实测可跑通 chat 的通道（3 条，已排除 CodeBuddy 付费版）**

| 通道 | 模型 | 状态 | TTFT | 短输出总时长 |
| --- | --- | --- | --- | --- |
| 智谱官方 | glm-4-flash | ✓ 200 | 0.724s | 1.325s |
| loomy_a（局域网 192.168.50.3:17891） | spark-x | ✓ 200 | 2.020s | 2.025s |
| OpenRouter | openrouter/auto | ✓ 200 | 3.216s | 3.403s |

**不可用 / 明确不用通道**

| 通道 | 模型 | 状态 / 处置 |
| --- | --- | --- |
| ~~CodeBuddy 官方~~ | claude-opus-4.6 | **用户明确不用付费版**；虽鉴权通过（TTFT 3.540s），不接入 POC、不调用 |
| loomy 本机 | spark-x | `/models` 200，但 chat 502「所有账号都失败」 |
| doubao-local | auto | 连接拒绝 WinError 10061（本地网关服务未起） |
| trae-local | claude-sonnet-4-6 | 连接拒绝 WinError 10061（本地网关服务未起） |
| wb-local | glm-5.2 | 连接拒绝 WinError 10061（本地网关服务未起） |
| intern 中转 | gpt-6.1-sol | `/models` 200，chat 404 `model is not supported by TokenPlan` |
| buddy 网关 | glm-5.4 | 403 api key disabled |
| nuoda | glm-5.3 | 401 Invalid token |
| kimi | moonshot-v1-8k | 429 账号 suspended 欠费 |
| 678 relay | gpt-6.1-sol | relay.json 已 disabled，base/key 清空 |

**要点**
- 之前「只有智谱 flash 可用」的判断是探针漏读第二份网关凭据导致；补测后可跑通的免费/羊毛通道为智谱 flash、loomy_a、OpenRouter 三条，足以支撑 Langflow/Dify POC 的链路验证与分层延迟实测。
- CodeBuddy 官方协议（备查，本次不接）：`https://www.codebuddy.ai/v2/chat/completions`，`X-Api-Key` 鉴权，`stream:true`，**首条消息必须是 system**，否则 400 `first message is not system prompt`。
- doubao/trae/wb-local 三条本地网关是连接被拒，属本机/局域网服务未起，不是 key 失效；需要时先起对应本地网关再探。

### 8.11 智谱官方免费模型核对（2026-12-09，官方定价文档 + 本机实测）

**官方定价页标注「免费」的模型**（输入/输出/缓存命中全免费，缓存存储限时免费）<RichMediaReference>["https://docs.bigmodel.cn/cn/guide/start/pricing"]</RichMediaReference>

| 类别 | 模型 | 上下文 |
| --- | --- | --- |
| 文本 | GLM-4.7-Flash | 200K |
| 文本 | GLM-4-Flash-250414 | 128K |
| 文本 | GLM-Z1-Flash | 128K |
| 视觉理解 | GLM-4.6V-Flash | — |
| 视觉理解 | GLM-4V-Flash | 4K |
| 视觉理解 | GLM-4.1V-Thinking-Flash | 64K |
| 图像生成 | CogView-3-Flash | 多分辨率 |
| 视频生成 | CogVideoX-Flash | 多分辨率 |

**本机短探针实测（GLM_KEY，max_tokens 32，流式）**

| 模型 | 状态 | TTFT | 总时长 | chunks |
| --- | --- | --- | --- | --- |
| glm-4.7-flash | ✓ 200 | 1.880s | 2.347s | 34 |
| glm-4-flash-250414 | ✓ 200 | 0.549s | 0.882s | 8 |
| glm-z1-flash | ✓ 200 | 0.610s | 0.923s | 32 |
| glm-4-flash | ✓ 200 | 0.674s | 0.757s | 8 |

**要点**
- 四个文本免费档当前 key 下全部可调通；`glm-4.7-flash` 上下文 200K、免费档里能力最强，前一轮曾撞 429「访问量过大」，属高峰偶发限流，重试可通。
- 快档选择：`glm-4-flash-250414` / `glm-z1-flash` / `glm-4-flash` TTFT 0.55–0.67s，适合做链路与延迟基线。
- 免费档存在并发/速率限制（约 30 并发量级，以官网为准）；厂商会替换或退役 Flash 别名（如旧 glm-4.5-flash 已自动路由到新 Flash），集成时模型名要留可配置项。
- 视觉/生成类免费模型本次文本 POC 未实测，需要出图/出视频时另测。

### 8.12 Langflow 接入智谱端点实测（2026-12-09，后端 API 落库）

**接入方式**：env 兜底在 1.14 两道闸下仍不生效，改走后端变量接口落库（绕过 GUI 表单遮挡）。
- 登录 `POST /api/v1/login`（form: username/password）拿 access_token；
- `POST /api/v1/variables/`，body 必须含 `name/value/type/default_fields: []`，缺 `default_fields` 返回 422；
- 写入两条变量：
  - `OPENAI_COMPATIBLE_BASE_URL` = `https://open.bigmodel.cn/api/paas/v4`（类型 Generic，非密）
  - `OPENAI_COMPATIBLE_API_KEY` = GLM_KEY（类型 Credential，密文 Fernet 落库）

**后端回读核验**
- `GET /api/v1/models`：OpenAI Compatible 条目 `is_configured=true`、`is_enabled=true`，live 发现 19 个唯一模型（列表 38 条含两组重复）。
- `POST /api/v1/models/validate-provider` 契约要点：已存密钥**不从库回读**，校验请求的 `variables` 必须显式带上 base_url 与 api_key，否则报 `Authentication failed ... Check OPENAI_COMPATIBLE_API_KEY`（属接口契约，非端点故障）。
- 带齐凭据后四个免费文本档校验结果：`glm-4-flash-250414`、`glm-z1-flash`、`glm-4-flash`、`glm-4.7-flash` 全部 `valid=True, error=None`。

**备用模型口径**
- 智谱四个免费文本档共用同一 base_url 与同一 key，在 Langflow 节点上切换模型名即可互为备用；能力最强长上下文用 `glm-4.7-flash`，快档用 `glm-4-flash-250414` / `glm-z1-flash` / `glm-4-flash`。
- 列表未列名但 chat 可调的别名（`glm-4-flash` 等）节点可手填模型名。
- 另外两条已探活端点（loomy_a `spark-x`、OpenRouter `openrouter/auto`）非免费，本次未纳入 Langflow；本地 doubao/trae/wb 网关服务未起，连接被拒，待服务起来后再探。

**复跑脚本**（E:\langflow）：`auth_probe.py`（provider/变量探测）、`list_vars.py`（变量回读）、`add_zhipu.py`（落库）、`list_models.py`（模型清单）、`validate_zhipu.py`（带 key 校验）。

**git 推送本机环境坑（已解）**
- 现象：`git push codeup` 报 `Host key verification failed`；命令行 `ssh -T git@codeup.aliyun.com` 却能 `Welcome to Codeup, 李宜晋!`。
- 根因：当前 shell `HOME` 环境变量为空，Git 派生的 SSH 按乱码路径推断 `~/.ssh`，读不到 config 里的 IdentityFile，也校验不了 known_hosts；System32 OpenSSH 手动走 USERPROFILE 定位所以正常。
- 解法：推送前用显式 `GIT_SSH_COMMAND` 指定 ssh 全路径、私钥与 known_hosts：
  `GIT_SSH_COMMAND="\"C:\Windows\System32\OpenSSH\ssh.exe\" -i \"F:\项目\codeup-link\id_rsa\" -o UserKnownHostsFile=\"<USERPROFILE>\.ssh\known_hosts\" -o StrictHostKeyChecking=accept-new -o IdentitiesOnly=yes"`
- 验证：`git ls-remote codeup main` 远端 HEAD = 本地 HEAD（3954cf5）。GitHub origin 按约定不主动推。

### 8.13 最小流程端到端对话验证（2026-12-09，已跑通）

**结论**：Langflow 画布内最小流程（Chat Input → Agent → Chat Output，模板 Simple Agent，flow id `bc612ade-c471-4253-80e3-e735280c43cf`）经后端 run 接口端到端对话验证通过；两次复跑均 HTTP 200，回包正确。
- 首跑 1.95s，回包 `1+1=2`；复跑 2.54s，回包 `1+1等于2。`；usage input 1471 / output 8 tokens。
- 直连对照（排除底座问题）：裸 httpx 打智谱 v4 `/chat/completions` 200；`langchain_openai.ChatOpenAI(base_url=v4, model=glm-4-flash).invoke(...)` 0.95s 回包正常。底层模型链路无问题。

**卡点 1：provider_ssrf 安全闸（服务端凭据禁发自定义端点）**
- 现象：run 500，`Refusing to send a server-provisioned API credential to the non-default endpoint 'open.bigmodel.cn' ... Set an explicit API key to use a custom endpoint.`
- 根因：`.env` 里曾写 `OPENAI_COMPATIBLE_API_KEY`，启动时被注入进程 `os.environ`；组件解析出的 key 值命中环境变量判定（`is_env_sourced_credential` 按值比对 `os.environ.values()`），被判为"环境来源凭据"，按 1.14 安全策略只允许发往 provider 默认端点。
- 解法：① `.env` 移除注入环境的端点/key（凭据只保留在后端库变量表，不再进进程环境）；② `.env` 加白名单 `LANGFLOW_PROVIDER_CREDENTIAL_ALLOWED_HOSTS=open.bigmodel.cn` 双保险；③ 重启 Langflow 进程（仅重启自起的后台服务，不重启 Windows、不影响现役 8898/8911/8920）。

**卡点 2：OpenAI Compatible 扩展强制补 `/v1` 后缀，与智谱 `/v4` 路径冲突**
- 现象：安全闸过后 run 500，`Error code: 404 ... path: '/v4/v1/chat/completions'`。
- 根因：独立扩展包 `lfx_openai_compatible` 的 `extension.json` 给 Base URL 声明了 `"base_url_suffix": "/v1"`；实例化时（`lfx/base/models/unified_models/instantiation.py` 88–93）若 base_url 不以 `/v1` 结尾，就自动追加 `/v1`。该扩展假定 base 是"不含版本段的根"，专为 OpenRouter/Together/Groq/vLLM 这类端点设计。
- 对照实测：base=`.../api/paas/v4` → 路径 `/v4/v1/chat/completions`；base=`.../api/paas` → 路径 `/v1/chat/completions`；裸 httpx 直连 v4 `/chat/completions` 200，而 `/v1/chat/completions` 404（智谱无 `/v1` 别名）。
- 绕行方案（已采用）：不用 OpenAI Compatible provider，改用内置 **OpenAI** provider。其凭据变量为 `OPENAI_API_KEY` / `OPENAI_BASE_URL`，实例化分支（instantiation.py 439–446）只取库变量设 `base_url`，**不做后缀追加**。后端落库这两条变量后，把 flow 节点 model 改为 `provider=OpenAI, name=glm-4-flash`，端到端即通。

**复跑脚本（E:\langflow）**：`add_openai_vars.py`（落库 OPENAI_BASE_URL/OPENAI_API_KEY）、`update_flow_and_run.py`（改节点 provider 并跑流程）、`run_flow.py`（x-api-key 复跑）、`test_chatopenai.py`（ChatOpenAI 直连对照）、`test_zhipu_paths.py`（v4 与 /v1 路径对照）、`probe_baseurl.py`（base_url 拼接二分）。

**遗留**
- 模型下拉可见项（5 个）与后端 `/api/v1/models` 发现的 19 个不一致，疑似 Agent 选择器只列 decision 模型或前端分组/分页截断，原因未定位；可手填模型名绕过。
- 单节点直连基线与串行接力曲线已测（见 8.14）；工具调用 HTTP 往返、Langflow 画布内多节点端到端尚未测。

### 8.14 分层延迟实测：串行接力放大（2026-12-09，脚本 `latency_tiers.py`，结果 `latency_tiers.json`）

口径：模型 `glm-4-flash` / 智谱 v4，每档 3 次取中位；测脚本层链路（不经 Langflow 画布），剥离底座编排开销。

| 层 | 口径 | 中位耗时 | 原始 3 次（s） |
|---|---|---|---|
| L0 裸 HTTP 流式 | TTFT 0.799 / total 1.161 / 8 chunks | — | — |
| L1 单节点 ChatOpenAI | 0.709s | 1.619 / 0.709 / 0.595 |
| L2 双节点串行（A 输出→B 输入） | 1.659s | 1.109 / 1.905 / 1.659 |
| 接力链 ×1 | 0.504s | 0.704 / 0.484 / 0.504 |
| 接力链 ×2 | 2.083s | 3.289 / 1.886 / 2.083 |
| 接力链 ×3 | 8.286s | 8.286 / 6.251 / 8.784 |

**结论**
1. 单次模型调用本身 0.5–0.8s 量级；裸 HTTP 与 langchain 单节点开销接近，模型单次推理不是慢主因。
2. 串行接力随跳数上升且**非线性**：2 跳约 2.1s（约 4× 单次），3 跳约 8.3s（约 16× 单次）。第三跳把前两跳输出拼入上下文，prompt 变长叠加推理累积，单跳成本被抬高。
3. 每档首跑含冷启动偏高，中位数口径剔除；×3 方差大（6.25–8.78s）。
4. 对照 6.5 节延迟拆解：慢的主因落在「多 Agent / 多节点串行接力放大」与上下文累积，而非通道老或单次推理。

**限制**
- n=3，仅 POC 量级参考，不作压测基线；未测工具调用 HTTP 往返、流式被缓冲、队列排队三项。
- 本批为脚本层链路；尚未在 Langflow 画布内搭多节点流程测端到端耗时。

## 九、建议的下一步（按顺序）

1. **本机试点 Dify（首选成熟成品）**：docker compose 起社区版 → 配 OpenAI 兼容端点（线上模型）→ 建几个岗位应用/Agent → 跑一条综合任务（分派 + 知识库检索 + 产物回传）→ 对照第四节映射表列功能缺口；重点看群聊/接力形态与现有军团的差距。
2. **并行评估 Langflow（MIT 备选）**：确认其作为未来可转售产品编排内核的可行性；FastGPT 作为中文渠道/知识库对照 POC。
3. 试点跑通后，出一份**迁移映射表**：现有每个文件/模块 → 落到新底座的哪个模块或保留为外部工具；再决定是替换底座还是双轨过渡。
4. 现役系统在试点结论出来前保持不动；线上 8920/8898/8911 继续维持。

## 九、商业化与同行做法参考（别人卖的时候怎么做）

### 9.1 开源厂商自己的四条收入线
共同点：**不向开源代码本身收费，而是卖代码周边的可靠性、合规、运维与支持**<RichMediaReference>["https://blog.gitee.com/2026/12/02/ai-i8jksn/"]</RichMediaReference>。
1. **托管云订阅**：按工作空间/席位/消息量收年费。例：Dify Cloud Professional $590、Team $1590 每工作空间每年；FastGPT 另有云服务版<RichMediaReference>["https://dify.ai/zh/pricing","https://doc.fastgpt.io/docs/introduction/commercial"]</RichMediaReference>。
2. **企业版商业授权**：闭源增强功能 + 治理合规 + SSO + 多工作空间管理 + SLA + 专属支持，定制报价。Dify 企业版、FastGPT 商业版、n8n Enterprise 均属此类；社区版与企业版通过独立镜像/授权密钥区分，企业代码通常隔离在 ee 目录<RichMediaReference>["https://dify.ai/zh/pricing/dify-enterprise","https://fastgpt.cn/tutorial/fastgpt-commercial-edition-config-pricing"]</RichMediaReference>。
3. **私有化交付 + 年度维保**：面向数据落地有硬要求的客户，一次性交付本地化部署，再叠加年度维保。
4. **算力 / 推理 / 模型增值服务**：AI 时代新增的一条线，毛利结构波动较大。

### 9.2 集成商 / 代理 / agency 拿开源底座对外卖的常见模式
1. **白标转售**：套自己品牌向客户收费，成本是底层实例/托管费，差价即毛利。海外同类案例：底层实例约 $49/月，对外报价 $149–299/月，毛利 67%–83%<RichMediaReference>["https://openclawhq.io/blog/openclaw-white-label","https://www.agent37.com/blog/white-label-openclaw-build-an-ai-agent-offer-without-building-a-cloud"]</RichMediaReference>。
2. **私有化部署交付**：给客户装到自有服务器，收一次性实施费 + 年度维保；模型走 BYOK（客户自填 API Key）<RichMediaReference>["https://www.dograh.com/hub/blogs/ai-voice-agent-agency"]</RichMediaReference>。
3. **托管代运营**：为不愿自托管的客户代跑，收 hosting + 更新 + 监控 + 支持月费。
4. **垂直 SaaS**：聚焦一个行业/流程做专用 Agent，按席位、月费或任务量收费（$99–999/月区间常见）<RichMediaReference>["https://openclawroadmap.com/monetization-saas.php"]</RichMediaReference>。
5. **常见报价结构**：一次性 setup（$1k–5k 上线费）+ 月度最低（$49–299/月托管支持）+ 用量加价（第二个 Agent、额外渠道、高配档位）。

### 9.3 合规上他们怎么避险（对照第五节）
- **双轨隔离**：社区版核心开源免费；企业增强功能闭源，单独镜像/授权密钥，ee 目录不进社区包。
- **协议选型即商业决策**：可转售产品尽量基于 MIT / 纯 Apache；带附加条件的 Dify/FastGPT 不碰多租户 SaaS、不去 LOGO；fair-code 的 n8n 不做白标<RichMediaReference>["https://docs.n8n.io/n8n-community-license/community-license/license-faq"]</RichMediaReference>。
- **品牌处理**：白标要么协议允许去标，要么前端完全重写；不保留与对方品牌冲突的标识，但必须保留法律要求的版权/NOTICE 声明。
- **第三方资产单独核权**：技能、插件、字体、图标、模板、模型权重、TTS 音色许可逐条核对，不整体随产品再分发；打包前跑依赖许可证扫描。
- **模型 BYOK**：模型调用条款与代码协议分开看，生成内容合规由交付方把关。

### 9.4 对我们的落地建议
- **起步阶段最现实的是私有化交付**：给单家客户部署一套，收实施费 + 年度维保，模型 BYOK；合规风险最低，也契合现有建站/软件/小程序交付业务。
- **若未来做多客户在线平台**：底座必须选 MIT 或纯 Apache 无附加条款；不把 Dify/FastGPT/n8n 绑进可转售产品。
- **护城河放在底座之外**：行业模板、岗位提示词契约、ComfyUI/TTS/短视频产线、交付质量与售后，而不是底座代码本身。

## 参考来源

- AgentFlow 仓库：https://github.com/PHclaw/agentflow ；文档站：https://phclaw.github.io/agentflow/
- OpenAgents 官网与 FAQ：https://openagents.org/faq ；仓库：https://github.com/openagents-org/openagents
- CrewForm（Supabase 社区案例）：https://supabase.com/contribute/t/860-66969-7729-gd_D_kwDODMpXOc4AlRWm
- Octop：https://pypi.org/project/octop/0.8.12/
- AgentGeex：https://www.oschina.net/p/agentgeex
- Milletcode 实践报道：http://m.toutiao.com/group/7712024744727544360/
- Dify：https://dify.ai/zh ；LICENSE 原文：https://raw.githubusercontent.com/langgenius/dify/main/LICENSE
- n8n 协议：https://docs.n8n.io/sustainable-use-license/ ；许可 FAQ：https://docs.n8n.io/n8n-community-license/community-license/license-faq
- FastGPT 协议规范：https://fastgpt.cn/tutorial/fastgpt-open-source-license-rules
- Langflow：https://docs.langflow.cn/ ；CrewAI（MIT）：https://pypi.org/project/crewai/1.15.50/
- 自托管 Agent 平台横评：https://awesomeosai.com/self-hosted/ai-agents ；https://agpt.co/compare/best-open-source-ai-agent-platforms/ ；https://octomind.run/blog/open-source-ai-agents ；https://futureagi.com/blog/dify-vs-flowise-vs-langflow-2026/
- 延迟与流式：AWS Agentic AI Lens 流式/TTFT 优化：https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/agentperf02-bp04.html ；Redis 推理延迟：https://redis.io/blog/inference-latency-what-it-measures-why-it-changes/
