# 上游来源与授权（NOTICE）

本技能包（`marketing-engine`）由两个开源技能库整合而来，原样保留其目录结构与许可证。

## 1. coreyhaines31/marketingskills

- 仓库：https://github.com/coreyhaines31/marketingskills
- 版本：main 分支快照，2026-12-07 拉取（53 个技能）
- 授权：MIT（见 `LICENSE-MIT.txt`）
- 落位：`upstream/marketingskills/<skill-name>/`
- 本地改动：仅选择性使用其 `skills/` 目录，未改用例、文档、脚本；未修改任何 SKILL.md 内容。

## 2. robpalmer99/claude-code-copywriting-skills

- 仓库：https://github.com/robpalmer99/claude-code-copywriting-skills
- 版本：main 分支快照，2026-12-07 拉取（8 个技能）
- 授权：CC-BY-4.0（见 `LICENSE-CC-BY-4.0.txt`）
- 作者：Rob Palmer — https://robpalmer.com/blog/claude-code-copywriting-skills
- 落位：`upstream/direct-response/<skill-name>/`
- 署名要求：对外分享或改编其内容时，须保留指向上述博客的链接。本 NOTICE 即为留存署名。

## 3. 军团自建部分

`SKILL.md`、`references/business-context.md`、`references/cn-platform-rules.md`、`references/learnings.md` 为军团原创，口径见 `.agents/product-marketing.md`。

## 4. 使用边界

- 上游内容中的通用建议（如"写一个虚构客户故事""承诺 X 天见效"）与军团红线冲突时，**以军团红线为准**，不得直接照抄。
- 不把上游内容整段贴给客户或对外发布。
