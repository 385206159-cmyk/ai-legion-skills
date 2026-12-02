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
