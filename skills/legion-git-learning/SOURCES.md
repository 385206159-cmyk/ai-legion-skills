# 外部情报源（动手之前先调研）

用户要求：做之前先全网调研——skills 市场、GitHub 开源项目、博主教程都算。本文是**外部源账本**，与 `LEARNINGS.md`（内部 git 经验账本）并列，两条腿走路。

## 源分级（定可信度，不按热度）

| 级别 | 是什么 | 怎么用 |
|---|---|---|
| **S** | 官方文档 / 官方仓库（FFmpeg `filters.texi`、Remotion docs、平台官方帮助中心） | 参数与行为直接采信 |
| **A** | 成熟开源项目（MIT/Apache、有 issue、近期有 commit） | 抄实现思路与阈值，跑通再采信 |
| **B** | 一线从业者实测教程（带完整命令 + 实测数字） | 数字可采信，但必须自己复跑一遍 |
| **C** | 营销号 / 榜单 / 课程推销 | **只用来发现候选**，任何数字都不直接采信 |

铁律：**C 级源交给我的只有"去看看这个仓库"，不是"这个参数是 4%"**。

## 本次（2026-12-07）已验证的结论

| # | 结论 | 出处 | 级别 |
|---|---|---|---|
| E1 | `acrossfade=d=` 消切点爆音；视频 `xfade` 与音频 `acrossfade` 的 d 必须同值，且 `offset = 首段时长 − d` 才能画声同点 | FFmpeg `doc/filters.texi` + ffmpeg-cookbook | S |
| E2 | 语音淡入 0.3–0.5s、淡出 1–2s；"几十毫秒的 fade 就能消 click" | ffmpeg-cookbook `audio-fade` | A |
| E3 | `loudnorm=I=..:TP=-1.5:LRA=11`；网络视频 −16 LUFS，短视频/TikTok 类 −14 LUFS | 华为云 FFmpeg 系列 + 场景对照表 | B |
| E4 | Ken Burns `scale` 只在 **1.03–1.10** 之间像真机位，超 1.10 显假；pan 20–30px / 90 帧 | Remotion 模板课程（含可直接跑代码） | B |
| E5 | 竖屏 1080×1920 安全区：底部 **300–484px** 被文案/导航/进度条盖；右栏 120–220px；顶部 130–240px；字幕基线建议落在 62% 高（≈700px 距底） | Schedulin / StoryCut / EzUGC / QuickReel 四源交叉（平台无官方 spec，取各家最保守值） | B |
| E6 | 字幕可读性门禁：CPS（每秒字符）+ 停留时长，带 **CI exit code**（`pacing --strict`） | remotion-captioneer（MIT，npm 有包） | A |
| E7 | 候选清单：`video-shotcraft`（124 镜头卡，就是我们 promo-film 的谱系）、`ffmpeg-skill`（40+ 本地处理工具）、`remotion-dev/skills`（官方）、`OpenMontage`、`OpenMotion`、`huashu-art-motion` | 微博榜单一篇（数字不可信，仓库名可用） | C → 逐个自查 |

## 已采纳并落地

1. **安全区修正（E5）**：`promo-film/template/src/drama/Scenes.tsx` 五处底距改到安全线内——进度条 170→330、序号 156→330、CTA `top` 1520→1428（底边距底 360）、note 1496→1440、tail 260→340；CTA 宽 888→820（右边距 164，避开右栏）。原值 156/170 在抖音上会被自己的文案和导航条直接盖住。
2. **响度复核（E3）**：现有 `render_episode.ps1` 是两遍 loudnorm（先测后写）`I=-15:TP=-1.5:LRA=11`，落在 −14~−16 区间内 —— **结论是不用改**，并把"两遍 > 一遍"的依据记进来。
3. **缓推区间（E4）**：现有人物镜 `zoom` 缓推 1.04，在 1.03–1.10 合规区，上限锁 1.10。

## 待落地（已记账，别重复评估）

- 字幕 CPS 门禁（照 captioneer 的 `pacing` 思路，落成 `check_text.py`，阈值先按 12 字/秒）
- 切点 30ms 淡入淡出（E1/E2）：Remotion 侧在 Sequence 的 `<Audio>` 上加 `volume` 包络，或后期 ffmpeg 处理
- `ffmpeg-skill` 的 40+ 工具清单逐条比对，补齐我们缺的（横转竖、静音段裁剪）
- `remotion-dev/skills` 官方仓库 clone 比对一次，看有没有我们没用的官方最佳实践

## 调研预算（防止调研变成拖延）

- 单次调研 ≤ 8 条 query，≤ 20 分钟
- 每条查询只允许产出"可落成参数/脚本/判据"的结论；只讲概念的当场丢弃
- 同一结论两个以上独立源冲突时，取最保守值并注明"平台无官方 spec"
- 调研完必须至少落地一条，否则视为没调研（写进 SKILL.md 停止条件）
