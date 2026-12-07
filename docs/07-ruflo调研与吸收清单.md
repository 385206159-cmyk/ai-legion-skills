# ruflo（原 claude-flow）调研与军团吸收清单

> 调研人：军团7　｜　日期：2026-12-07　｜　触发来源：抖音「Aaron Ai Made Simple · 60 个 AI agents 同时帮你开工」
> 方法：npm 实查 + 云主机真机安装 + `init --codex` 实跑 + `hooks route` 实测。不依赖视频口述。

## 一、结论

**有价值，但值钱的不是「60 个 agent 同时开工」，而是它把「任务分级路由 + 记忆沉淀 + 写者所有权」做成了默认行为。**
建议「吸收机制」，不「整包替换军团」：军团现有 6 成员 + 执行器总线 + 台账已跑通，整包换掉会引入 Claude Code / Anthropic Key 依赖和 60 agent 的漂移风险。

## 二、核实过的事实

| 项 | 实测结果 |
|---|---|
| npm 包 | `ruflo@3.84.0`，MIT，仓库 `github.com/ruvnet/ruflo`（npm 包名仍为 `claude-flow`） |
| 无 Claude Code 能否初始化 | 可以。`npx ruflo@latest init --codex` 在空仓库跑通：11 files created、4 skills installed（`swarm-orchestration` / `memory-management` / `sparc-methodology` / `security-audit`），生成 `AGENTS.md`、`.agents/config.toml`、`.codex/`、`.claude-flow` |
| 默认执行器 | Claude Code（需 `ANTHROPIC_API_KEY`）；也支持 Codex CLI（本机在 `/opt/nodejs/22/bin/codex`）与任意 OpenAI 兼容端点 |
| 插件安装 | `codex plugin add ruflo-core@ruflo` 因 marketplace 抓取 **ETIMEDOUT 失败**，提示手动 `codex plugin marketplace add ruvnet/ruflo --ref main` |
| 路由实测 | `hooks route --task "把 console.log 删除并把 var 改成 const"` → 判给 **architect，置信度 58%**（pattern 库只有 `api-task 58%` / `swarm-task 53%` / `memory-task 47%`）。说明冷启动路由器只是语义近似猜，宣传的 89% 来自训练后的 SONA，不是默认状态 |
| 本地安装 | `npm i ruflo` 后直接跑 `node node_modules/ruflo/bin/ruflo.js` 报 `ERR_MODULE_NOT_FOUND: .../@claude-flow/cli-core/output`（该包没 package.json、dist 只有 src）；`npx` 正常。`--force` 重装会移除 563 个包，安装态更乱 |
| 硬纪律（其 `AGENTS.md`） | `hierarchical` / `maxAgents 8`（CLAUDE.md 写 6-8）/ `specialized` / `raft`；明确「swarm 用于 3+ 文件改动、新功能、跨模块重构；单文件、简单修复、文档、配置不开 swarm」 |

## 三、真正值得吸收的 4 个机制

1. **三层成本路由（Tier 1 WASM $0 / Tier 2 小模型 / Tier 3 强模型）**
   价值不在模型名单，而在「先判断这活要不要调模型」。军团现在是「所有文本都走线上模型」，等于没有 Tier 1：删 console、改变量名、格式化、字段改名这类确定性变换本该用脚本做，零 token。这一层能直接省掉相当一部分调用。
2. **蜂群规模纪律 + 何时用/何时不用**
   `maxAgents 6-8`、层级拓扑，并明确「3+ 文件改动才开 swarm；单文件、改文档、改配置不开」。这比「60 个 agent」有用——军团缺的正是「什么时候不该并发」的判定。
3. **记忆的召回—沉淀闭环**
   开任务前 `memory_search` 召回历史模式，完成 `memory_store` 回写，hook 在 pre-task/post-task 自动触发。军团现在只有台账（记事实）+ 手册（记流程），缺「同类任务第 N 次做时自动召回上次的坑」。
4. **单一契约 + 写者所有权 + 收据**
   `AGENTS.md` 的不变量：同一 worktree 不许两个写者；子 agent 只能减能力不能加权限；每个有后果的动作留 policy receipt；未授权不自动 commit/push/merge。军团多条执行线并发写 `E:\llmsrv` 已踩过覆盖坑，这几条正是解药。

## 四、军团现状对位

| 能力 | ruflo | 军团现状 | 差距 |
|---|---|---|---|
| 角色分工 | 100+ agent 定义 | 6 成员 + 岗位 skill（ARCH/SKILL/CODE/PROMPT…） | 不缺角色，缺「按任务自动选角色」 |
| 模型成本 | 3 层路由，简单活 0 token | 全走线上模型，本地只做图/视频 | **最大差距** |
| 记忆 | HNSW 向量库 + hook 自动召回 | ledger 台账 + 手册，人工检索 | 缺自动召回 |
| 并发 | queen/worker + 共识 + worktree 隔离 | 执行器总线 + 端口/进程隔离 | 缺写者所有权与租约 |
| 接入门槛 | 需 Claude Code / Anthropic Key（或 Codex） | 已有 Codex + 豆包桥 + Kimi | 可走 Codex 路线 |

## 五、不建议照搬

- **60 个 agent 并行**：作者默认 6-8 个；60 个在真实仓库只会带来漂移和合并冲突，视频里是演示态。
- **5 种共识算法**：军团是单机多进程，SQLite 一把锁足够。
- **170+ MCP 工具 / 32 个插件**：多为编码场景，与「获客内容 + 建站 + 视频」主线不匹配，只增加攻击面。
- **整包依赖**：实测本地安装与插件市场都不稳，把生产链路挂上去风险高于收益。

## 六、三步吸收计划

**第 1 步（半天，收益最大）：军团加 Tier-0/Tier-1 前置判定**
在派发 prompt 前加 `route.py`：命中「确定性变换」（正则替换、改名、格式化、字段映射、文件搬运）→ 脚本执行，0 模型调用；「单文件小修」→ 小模型；「跨文件/架构/多步」才进强模型或 swarm。
验收：近 30 条历史任务回放，统计被拦下比例与误判（本可脚本却调模型 / 本需模型却给脚本）；目标拦截率 ≥20%，误判 ≤5%。

**第 2 步（1 天）：任务前召回**
把 ledger + 手册 + `LESSONS.md` 建轻量索引（SQLite FTS5 即可，不必上向量库），派发时按任务描述召回 Top-3 历史坑，附在 prompt 尾部。
验收：抽 10 条重复类任务，看是否召回上次踩坑记录；不准的写进规则文件。

**第 3 步（1 天，可选）：Codex + ruflo 实验线**
只在**独立 worktree** 里试：`npx ruflo@latest init --codex` + `codex` 执行，跑 1 个真实小需求，度量 token 与一次通过率，与现有执行器总线对比。跑不动或收益不明显就停，不进主线。

## 七、限制

- 「省 75%」是官方口径，未在本机复现；本机只复现「路由命令能跑，但冷启动判断不准」。
- 安装验证在云主机 Linux（Node 22.23.4 / npm 10.9.9）；Windows 侧（`F:` 盘军团仓库）尚未安装验证，Windows 需 Node 20+。
- ruflo 迭代快（3.80→3.84 一周内多次），接口与包结构可能再变；任何接入都要锁版本。
