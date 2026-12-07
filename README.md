# AI 军团能力生产核心

本仓库只做一件事：把“怎么生产能力”变成所有 Agent 每次任务都能执行的前置契约。

## 每次任务先读

1. 先读根目录 [`CORE.md`](CORE.md)，按 8 条硬规则执行。
2. 只有任务要求**生产或改造提示词、智能体、Skill、工作流、AI 工作台、能力母体**时，再读 [`skills/capability-producer/SKILL.md`](skills/capability-producer/SKILL.md)。
3. 普通文案、做图、剪视频、查资料、改代码、跑业务单，只执行 CORE 8 条，不加载完整技能。

## 三种接法

### 1. 支持 `AGENTS.md` 的 Agent（Codex / Claude Code / Cursor 等）

仓库根目录的 [`AGENTS.md`](AGENTS.md) 已经写好前置指令。把仓库放进项目，或把该文件内容合并进项目根目录的 `AGENTS.md`。

### 2. 不支持 `AGENTS.md` 的 Agent

把 [`prompts/core_injection.md`](prompts/core_injection.md) 贴进系统提示或任务开头。它只有 8 条，不占多少上下文。

### 3. 本地 Skill 目录

```powershell
git clone https://github.com/385206159-cmyk/ai-legion-skills.git
powershell -ExecutionPolicy Bypass -File .\scripts\sync.ps1 -Target "D:\your-agent\skills"
```

同步脚本只复制 `capability-producer`，不会覆盖目标目录里的其他技能。

## 直接读取的稳定地址

- 核心契约：`https://raw.githubusercontent.com/385206159-cmyk/ai-legion-skills/main/CORE.md`
- 完整技能：`https://raw.githubusercontent.com/385206159-cmyk/ai-legion-skills/main/skills/capability-producer/SKILL.md`
- 短注入：`https://raw.githubusercontent.com/385206159-cmyk/ai-legion-skills/main/prompts/core_injection.md`

## 目录

```text
CORE.md                          # 8 条硬规则，所有任务常驻
AGENTS.md                        # 支持 AGENTS.md 的 Agent 自动前置
prompts/core_injection.md        # 不支持 AGENTS.md 时的短注入
skills/capability-producer/      # 能力生产完整技能
scripts/sync.ps1                 # Windows 同步到本地技能目录
scripts/sync.py                  # 跨平台同步
registry.json                    # 机器可读清单
```

## 为什么不放原始长文

原文里的“一个提示词生产一切”是包装，不是执行契约。真正能复用、能验收、能防止空谈的，是 CORE 里的 8 条规则和 `capability-producer` 的工序。原始长文不收录，避免把人格设定、固定启动器和输出菜单带进每个 Agent。

## 版本

`1.0.0` · 2026-12-02


---

## 交接（军团7，2026-12-07）

本仓库同时是「AI军团能力库」与两条获客短视频生产线（国内剧情片 / 海外英语系列）的代码与文档底座。完整交接资料在 `docs/`：

- `docs/00-交接总览.md` — 项目是什么、当前进度、未完成项与风险、接手第一件事
- `docs/01-项目进度与路线.md` — 12-03→12-07 路线演进（12 个阶段）、决策依据、对错复盘
- `docs/02-视频制作手段.md` — 两条生产线：剧情片六段流水线 + CodeCut 24 秒系列；参数、验收线、坑
- `docs/03-本地模型与工具.md` — ComfyUI/模型实测清单、Python、ffmpeg、Remotion、HyperFrames、CodeCut、发布引擎、台账、端口与 Git 凭证
- `docs/04-Skills清单.md` — 17 个 skill 的用途、依赖、状态
- `docs/05-平台发布与已发清单.md` — 双账号、三条发布通道、已发作品与真实数据、平台规则风险、英语系列发布缺口
- `docs/06-被否路线与教训.md` — 做不通的路线、被否决的创作方式、流程教训、能力边界
- `docs/07-ruflo调研与吸收清单.md` — ruflo/claude-flow 真机评估、4 个可吸收机制、三步计划

机器可读清单 `registry.json` 已补齐到 20 个 skill（v1.3.0，2026-12-07）。

---

## 销售逻辑层（marketing-engine，2026-12-07 新增）

军团原本强在"能出片"，弱在"片子为什么能让人掏钱"。`skills/marketing-engine/` 补的是这一层：客户原话（VOC）→ 角度钩子 → 卖点排序 → 异议与成交 → 漏斗诊断 → 平台合规。

- 入口：`skills/marketing-engine/SKILL.md`（含 9 条路由表 + 与制作层技能的分工边界 + 红线）
- 共用事实底座：`.agents/product-marketing.md`（四条业务线、ICP、客户原话、口径、证据白名单、竞品位置）
- 国内平台红线与触发词替换：`skills/marketing-engine/references/cn-platform-rules.md`
- 上游：`coreyhaines31/marketingskills`（MIT，53 个技能）+ `robpalmer99/claude-code-copywriting-skills`（CC-BY-4.0，8 个直复营销技能），原样保留在 `vendor/`，署名见 `NOTICE.md`

用法一句话：**任何视频/图片/文案/私信话术，先跑 "一句钩子 + 三条卖点 + 一条证据"，再交制作层**。


体积说明：仓库工作区约 1.7 GB，其中 `skills/promo-film/template` 的 node_modules 与素材、`vendor/` 的第三方二进制、`_work/` 与 `out/` 中间产物均已由 `.gitignore` 排除，入库只含代码、脚本、话题/人物 JSON 与文档（约 1.2 MB）。大素材在本地 `F:\Comfy-Desktop\...\output\` 与 CDN。
