# legion-git-learning · 军团 Git 经验萃取与反馈闭环

## 什么时候用

- 每次开工第一件事（用户明确要求：先读军团成员的提交再动手）
- 拿到一个新仓库、或要接手别人的视频线
- 用户说「你的能力要不断提升」「从 git 里学」「反馈给军团成员」

## 核心逻辑（五段闭环，双源）

```
⓪ 外部调研（动手前必修）  全网 / GitHub / skills 市场 / 博主教程 → SOURCES.md（附源分级）
① 采集  git log --all  →  candidates.json（脚本只整理证据，不生产结论）
② 判定  逐条过判据：能不能落到 参数/脚本/判据 三者之一
③ 落地  改到自己这条线的 skill/脚本，并**实测**（拿真实素材跑，不靠读代码判断）
④ 反馈  commit `learn: ...` + push 双远端，下一步成员 pull 就能用
```

**两个源，缺一不可**：
- **内部源**（`LEARNINGS.md`）：军团成员的 git 提交——踩过的坑、试过的参数，别人已经付过学费。
- **外部源**（`SOURCES.md`）：GitHub 开源实现、skills 市场、官方文档、博主实测——别人已经跑通的做法。

只看内部会重复造轮子，只看外部会抄回不适配我们素材的参数。**先用外部确认「业界怎么做」，再用内部确认「我们自己怎么踩过」**，两边对得上才落地。

**关键纪律**：没有实测的经验不许标"已落地"。抄 commit message 转发一遍，等于没学；抄博客参数不跑一遍，等于没查。


## 一、采集

```powershell
$py='F:\AI漫剧生产线\工具\py311\python.exe'
& $py 'F:\cc\products\ai-legion-skills\skills\legion-git-learning\scripts\learn.py'
```

- 默认按 `_watermark.txt`（commit sha，随仓库走）过滤已读，只处理更新的提交
- `--all` 全量重扫（首次或重建账本时用）
- `--since 2026-12-01` 指定日期
- `--limit N` 单次配额，默认 40，超出记为 skipped 留到下次
- 输出 `_work/candidates.json`：每条含 `sha / date / author / subject / body / files`
- 只挑 message 命中 `fix|rule|feat|opt|perf|h3|viral|prompt|audio|mix|字幕|配音|口播|门禁|坑|参数|阈值|配方` 的提交；docs/chore/同步类直接跳过

## 二、外部调研（动手前的必修）

用户明确要求：**做之前先全网调研**，skills、开源代码、GitHub、博主教程都算。巡检路线固定四条：

| 路线 | 具体怎么找 | 拿到什么 |
|---|---|---|
| 官方文档 | FFmpeg `doc/filters.texi`、Remotion docs、平台帮助中心 | 参数的确切语义与默认值（唯一能直接采信的） |
| GitHub 开源 | 按能力搜仓库（字幕同步、批量剪辑、Ken Burns、音轨混合） | 可直接抄的实现思路与阈值 |
| skills 市场 | ClawHub / CocoLoop / 各 agent skills 仓 | 别人封装好的工作流，省一次重造 |
| 博主实测 | 带完整命令 + 实测数字的教程 | 数字候选（必须自己复跑） |

**源分级**（S 官方 / A 成熟开源 / B 从业者实测 / C 营销号）：
- S → 参数直接采信
- A → 抄思路，跑通再采信
- B → 数字可用，但必须在本机复跑一遍
- C → **只用来发现候选仓库名**，任何数字都不采信

落笔：把结论写进 `SOURCES.md`，一行一条，必须带 `出处 + 级别`。没写进文件的调研等于没做。

**冲突处理**：同一结论两个以上独立源打架（尤其平台 UI 尺寸，官方从不公布 spec），取最保守值并在条目里注明"平台无官方 spec"。

## 三、判定（三条判据，缺一不收）

1. **可落到具体物**：必须能说清改哪个文件的哪一行/哪个参数/哪条阈值。只写「要注意画质」这种不收。
2. **有出处**：记 commit 短 hash + 作者。同一经验被多人重复提交时，取最早那条。
3. **可验证**：能设计出一个用真实素材跑的动作。设计不出来 = 这条不该进账本。

判定后分三档落笔：
- **已落地**：改了文件 + 实测了，写清实测数值
- **待落地**：认了但没接，写清「为什么没接」和「接入点」，防止下次重复评估
- **不适用**：看过了明确不接，写清理由（防止下一个人再翻一遍）

## 四、落地

只改自己这条线的文件，不动别人的 skill。跨线引用时**移植 + 标出处**，不要直接改对方源码（对方还在迭代，会冲突）。

本次范例（L1/L2 的落地方式）：
- 移植：`h3-digital-human/scripts/head_motion.py`（写死 ROOT、只吃 png）→ `geo-drama-pipeline/scripts/check_head.py`（吃 mp4、带退出码、可进闸门）
- 移植时踩的坑：`cv2.imread` 在 Windows 读不了含中文的路径（`%TEMP%` 落在中文用户名下），必须 `np.fromfile` + `cv2.imdecode`；临时目录也挪到 ASCII 路径 `F:\cc\products\_work\drama\_head_tmp`

## 五、反馈给军团成员

```powershell
# 双远端 + 作者固定为军团5
$r="F:\cc\products\ai-legion-skills"
$env:GIT_TERMINAL_PROMPT="0"; $env:GIT_SSH_COMMAND="C:/Windows/System32/OpenSSH/ssh.exe"
git -C $r add -A
git -C $r -c user.name="军团5" -c user.email="385206159-cmyk@users.noreply.github.com" commit -m "learn: <一句话说清学到什么、落到哪>"
git -C $r -c http.proxy=http://127.0.0.1:17890 push origin main
git -C $r push codeup main:main
```

commit message 规范：`learn: L<n> <经验一句话> —— 落到 <文件>`，正文写实测数值。别人 `git log --grep learn` 就能一次看全部经验增量。

推完把水位更新为最新 commit sha（水位必须进仓库，别放 `_work`）：

```powershell
git -C $r rev-parse HEAD | Set-Content "F:\cc\products\ai-legion-skills\skills\legion-git-learning\_watermark.txt"
```

## 停止条件（防噪音）

- 新增未读提交 = 0 → 直接跳过，**不产生空提交**
- **外部调研预算**：单次 ≤ 8 条 query、≤ 20 分钟；写完必须至少落地一条，否则视为没调研
- 只产出"概念/理念"不产出参数或判据的结论，当场丢弃，不进 SOURCES.md
- 单次最多收录 8 条，超出留到下次（避免一次改太多、无法归因）
- 同一经验连续两次判定为「待落地」且无进展 → 降级为「不适用」或删除，不许挂着占位
- 落地改动后 `py_compile` / 脚本自检不过 → 不提交，先修

## 验收线

- `candidates.json` 里每条 picked 都能在 `git show <sha>` 里对得上
- 「已落地」条目必须有**实测数值**（例：头动量 5.88% 脸宽），不能只有"已验证"
- 反馈提交里同时含：账本更新 + 至少一个 skill/脚本改动
- 外部结论必须有**级别 + 出处 URL**；B/C 级数字没在本机复跑过的，不许写进 skill 的参数
- 双远端 `ls-remote` 都指向同一 commit

## 已知限制

- 只能看到**推到仓库的**经验，本地没提交的实验不在视野内
- 跨仓库（`E:\llmsrv` 等服务端仓库）不在本 skill 范围，要另接一条采集
- 判定环节仍需 agent 读正文，不能全自动（全自动会把"同步类提交"误判成经验）
