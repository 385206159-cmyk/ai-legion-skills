# NOTICE — 来源、许可与改动

本目录 `promo-film` 是一个组合能力包。原始资产并非本项目原创，按各自许可收录，改动部分列在下方。

## 收录的第三方资产

### 1. video-shotcraft（主要来源）

- 上游：https://github.com/Vincentwei1021/video-shotcraft
- 作者：Vincent Wei（抖音 / 小红书 / X：@Vincent）
- 许可：**Apache License 2.0**（全文见 `LICENSE-video-shotcraft.txt`）
- 收录范围：
  - `references/shots/` — 124 张镜头配方卡（10 类）+ `ATTRIBUTION.md`
  - `references/*.md` — pipeline / aesthetic-rules / music-beat-sync / sound-design / final-review / jianying-export / sfx-sourcing / guided-free-creation / workbench / publish-upload-post
  - `references/sequences/` — 全片桥段模板
  - `template/` — Remotion 成片工程
- 未收录：`demos/`（各卡 demo 源码，约 190MB）、`gallery/`（样片视频，不在 git 里）、`assets/audio/bgm/`（BGM 音频）。需要逐镜实现时按卡片"参考实现"字段回落上游仓库取 demo。
- 说明：上游 SKILL.md 提到的 `workbench/`、`jianying-export/`、`publish/`、`assets/lib/` 脚本本包未收录，只保留方法论文档。

### 2. jit-motion

- 上游：https://github.com/jitOffice/jit-motion
- 许可：见 `vendor/jit-motion-LICENSE.txt`
- 收录范围：整个仓库（`vendor/jit-motion/`，含 SKILL.md、references、scripts/validate.py、assets/skeleton.html）
- 未收录：`.git`

## 本项目的改动（原创部分）

1. **`SKILL.md`** —— 完全重写。上游是英文产品宣传片视角、依赖 Remotion 单路线；本包改成中文、给出口播/门店场景、并列三条实现路线（Remotion / 本机 ffmpeg+H3 / 单文件 HTML），并把 `h3-digital-human` 的实测工程结论并入验收章。
2. **`scripts/pick_shots.py`** —— 新增。扫 124 张卡的 frontmatter 做检索与分镜草稿，替代"人工翻 cards"。
3. **`scripts/beat_grid.py`** —— 新增。不依赖 librosa（本机没装），用 ffmpeg 解码 + 能量包络自相关测 BPM，输出拍点/小节线/xfade 建议表。
4. **`scripts/local_assemble.py`** —— 新增。ffmpeg 多镜 xfade 拼接 + 人声/BGM/拟音三轨混音 + 响度归一，零云端积分。
5. **`scripts/qc_video.py`** —— 新增。抖动（帧内梯度相关，跳过切点）/ 黑场 / 响度 / 规格四项机检。

## 商用与署名

- 上述第三方资产均可商用（Apache-2.0 / 见 jit-motion 许可）。再分发时请保留本 NOTICE 与两份 LICENSE。
- **Remotion 引擎有独立许可**：个人与小团队免费，公司规模使用可能需要付费，需自行确认（https://github.com/remotion-dev/remotion/blob/main/LICENSE.md）。
- 发到社交平台时 @ 原作者纯属自愿，不强制。若愿意：抖音 @Vincent、小红书 @Vincent、X @VincentWei93。
