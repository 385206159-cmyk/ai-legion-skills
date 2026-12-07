---
name: legion-git-experience
description: 从军团成员（军团1–6/老板）的 git 提交记录里自动抽经验、归纳成可执行军规，并把反馈写成每人一份回写进仓库。适用于每次开工前复习"已知坑"、每次交付前把本批踩坑固化成规则、以及定期做全军团经验复盘时。
---

# 军团 git 经验回流（legion-git-experience）

一句话：**不在聊天里讲经验，把经验变成 commit 和规则文件。**

## 与 legion-git-learning 的分工（别重复造）

- **本 skill = 机械层**：把全军团提交扫一遍 → 归集 → 归纳成军规 → 产出每人一份反馈。全程可脚本重跑，不需要 agent 读正文。
- **`legion-git-learning` = 判定/落地层**：agent 读正文、按"可落到物/有出处/可验证"三条判据决定哪些真正改代码并实测。
- 顺序：先跑本 skill 拿候选与军规 → 再按 `legion-git-learning` 判据挑 ≤8 条真落地 → 落地后 commit `learn:`。
- 本 skill 的 `<成员>.md` 就是"反馈给军团成员"那一层，`legion-git-learning` 不重复生成。

## 什么时候跑

- **开工前**：读 `F:\cc\products\ai-legion\legion\team\feedback\RULES.md` 前 6 条，当作本次动手的硬约束。
- **交付前**（写台账之后、present 之前）：跑一次 `harvest.py` 增量，把这一轮新产生/新撞到的坑入库。
- **定期（周/里程碑）**：`--days 30` 看一次，把高频规则升级成机检门禁。

## 跑法

```powershell
# 增量（默认只看上次没处理过的提交）
& 'F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\.venv\Scripts\python.exe' `
  'F:\cc\products\ai-legion-skills\skills\legion-git-experience\scripts\harvest.py'

# 全量重建（规则库/状态清空重来）
... harvest.py --full
# 只看近 30 天
... harvest.py --days 30
# 干跑不写
... harvest.py --dry
```

无 Python 环境可直接用系统 python3；脚本只依赖标准库。

## 产出（都在 ai-legion 仓库 `legion/team/feedback/`）

| 文件 | 性质 | 用法 |
|---|---|---|
| `RULES.md` | 覆盖生成 | 军规排行，按命中次数排序，每条带命中成员与来源 sha |
| `LESSONS.md` | 追加 | 批次流水：本批新军规 / 再次撞到的（=还没形成肌肉记忆）/ 未归纳清单 |
| `<成员>.md` | 覆盖 | 给该成员的反馈：置顶他要改的、他本批提交 → 对应经验 |
| `_state.json` | 状态 | 已处理提交，防重复计数 |
| `_rules_index.json` | 索引 | 规则→次数/成员/来源 |
| `_feedback.json` | 明细 | 本批逐条（repo/sha/正文前 3 行） |

## 判定逻辑（可改 `harvest.py` 里的三张表）

1. **是否有经验信号**：`HIT` 正则（fix/bug/修复/坑/回滚/兜底/降级/被否/死路/卡死/漂移/覆盖…）。纯 docs/chore 且无这些词的一律丢弃。
2. **强弱**：`STRONG`（fix/修复/回滚/被否/死路/白屏/漂移…）标记"真踩过"，反馈里会标出来。
3. **映射成规则**：`RULES` 是 关键词组 → 可执行动作 的对照表。命中多组就多给几条。都不命中则记为"未归纳"，只进 LESSONS 待补清单，**不污染规则库**。

新增一类坑时：在 `RULES` 里加一组（关键词元组, 规则文字），重跑 `--full`。规则文字必须是"下次这样做"，不是描述过去。

## 反馈闭环（缺一层就不算做完）

1. 跑 harvest → 2. 看 `RULES.md` 前 6 条，确认与本次交付不冲突 → 3. 把 `<成员>.md` 与 `RULES.md` 一起 commit 到 ai-legion，推双远端 → 4. 台账 `chat_hub.db` 写一条（含本轮新军规数与触及成员）→ 5. 聊天里只讲"哪几条规则被升级、谁还在这条上撞"。

## 配套机检（军规落地成脚本，不是靠自觉）

| 脚本 | 对应军规 | 一句话 |
|---|---|---|
| `scripts/check_delivery.py` | 时间轴以帧数为唯一真值 | 宽高/帧数/时长/音轨/音画差/体积一次体检；音画差**按毫秒判不按帧**（AAC 填充约 21ms）；`--fps 0` 不校验（H3 24fps / Remotion 30fps 不能写死）；有 FAIL 退出码 1 |
| `scripts/bigfile_guard.py` | 大文件不进库 | `--repo` 审计历史大 blob；`--install` 写 pre-commit 钩子，超阈值直接拒提交 |
| `practices/2026-12-07_军规变机检.md` | — | 两次实测记录，含机检自己误判 4/4 的复盘 |

**纪律**：机检上线前必须拿真实素材跑一遍，能被误杀就先改判据，再谈拦截。

## 硬约束

- **只从 git 记录推**，不臆造经验、不把聊天里的结论当提交证据；没进仓库的结论要先 commit 再说它是经验。
- 规则库要收敛：同一句话不要在 LESSONS 里重复列出，重复只升频计数（`_rules_index.json`）。
- 老板的提交只进经验库，不生成"给老板的反馈"文件。
- 规则数 >30 时先合并同义项，否则军规会变成噪音。
- 脚本改动后必须 `--full` 重跑一次并抽查 3 条 `_feedback.json` 的正文是否对得上提交内容（防正则误配）。
