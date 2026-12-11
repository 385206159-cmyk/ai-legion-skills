---
name: vibe-motion-remotion
description: 用「代码渲染」做动效视频（Vibe Motion / Remotion / Three.js 路线），把界面演示、排名进度、地球航线、作品墙、客户 logo 动效、扫光金句做成 1080×1920 的透明/不透明片段，直接塞进口播成片做 B 面。取材自 github.com/vibe-motion/skills（第N个小梦同款方法论），上游 7 个子 skill 已内置在 upstream/。
---

# Vibe Motion 动效渲染（军团4 适配版）

## 什么时候用

- 口播片需要「专业感 B 面」：小程序对话演示、SEO/GEO 排名增长、外贸独立站全球覆盖、建站作品墙、客户 logo 动效、金句扫光字。
- 要动效但不想抽卡、不想花云端积分：这条路线全部由本机 node + Remotion 逐帧渲染，成本只有电费和一分钟左右渲染时间。
- **不要用**：真人出镜、口播人像、实拍场景 → 走 `h3-digital-human` / `local-biz-video`，本 skill 不替代它们。

## 三条铁律（上游作者的原话，也是踩过的坑）

1. **代码渲染，不是 AI 生视频**：画面是 React/Three.js/p5 算出来的，所以文字永不糊、字形永不崩、参数可改可复现。
2. **确定性帧**：所有状态必须由 `frame/fps/props` 算出，禁止 `Math.random()`、禁止依赖渲染顺序或计时器；Remotion 多进程乱序渲染，靠随机就会出闪烁。
3. **真实素材**：客户 logo 必须用官方原件（下载原图或客户给的原图），禁止用 CSS/SVG 拼一个"像的"；产品界面必须是真截图。拼出来的假 logo 在 B 端片子里一眼假。

## 选型对照：AI 视频模型 vs Remotion 代码渲染

开工前先判走哪条腿，不要默认抽卡：

| 维度 | AI 视频模型（Muse / Wan 等） | Remotion 代码渲染 |
|---|---|---|
| 原理 | 扩散模型逐帧生成 | React / Three.js / p5 逐帧算出 |
| 文字与图形 | 长文本易糊、字形偶崩 | 矢量清晰、参数可改可复现 |
| 复用 | 每条独立，改一字难重出 | 模板/组件可复用，改 props 重渲染 |
| 成本 | 烧额度 / 占本机显存 | 本机 node 渲染，仅电费 + 渲染时间 |
| 适用 | 氛围镜头、人像、场景运动 | B 面动效、界面演示、图表、排名/地球/作品墙 |
| 不适用 | — | 真人出镜、口播人像、实拍场景 |

一句话判据：要"可信"走实拍；要"专业感 B 面"走代码渲染；要"情绪/人像"走 H3 链。

## 业务 → 子技能映射（军团4 的 6 条业务线）

| 业务 | 用哪个 | 产出画面 |
|---|---|---|
| 小程序开发 | `upstream/wechat-2d-render` | 微信聊天/视频消息动效，演示"客户在微信里问、AI 秒回" |
| AI 客服 | `upstream/wechat-2d-render` | 同上，换成客服对话脚本 |
| SEO | `upstream/ruler-progress-render` | 尺子进度动画，演示"关键词排名从第 14 爬到第 1" |
| GEO / AI 搜索 | `upstream/threejs-earth-render` | 地球航线，演示"被 ChatGPT/豆包/AI 概览引用"的全球覆盖 |
| 建站 / 案例 | `upstream/remotion-3d-ticker` | 3D 竖滚作品墙，演示"做过哪些行业站" |
| 片头 / 品牌 | `upstream/pixel2motion`、`upstream/light-spotlight-render` | logo 矢量化动效揭示、扫光金句 |
| 整片品牌片 | `upstream/brand-launch-video-star` | 15–30s 发布片的方法论与校验脚本（asset/timeline schema） |
| 钩子 / 痛点 / 权益卡 | `upstream/remotion-kinetic-kit` | 两行大字钩子、重锤痛点句、编号权益卡、焦点拉入场 hook、FlashCut/LightSweep 转场；样例 `examples/biz-scenes/KineticHook.tsx` |

## 本机环境（DESKTOP-E82BS6A，实测）

- node v22.23.2 / npm 10.9.8 / pnpm 12.23.0 / git 2.55 —— 都已可用。
- bash 必须走 `C:\Program Files\Git\bin\bash.exe`（PowerShell 跑不了上游 .sh）。
- 网络：GitHub 与 npm 都要代理。每次调用前设：
  `$env:HTTP_PROXY='http://127.0.0.1:17890'; $env:HTTPS_PROXY='http://127.0.0.1:17890'; $env:NPM_CONFIG_REGISTRY='https://registry.npmmirror.com'`
- 上游脚本默认出 **ProRes 4444 .mov（带 alpha）**，体积大、不能直接发抖音。要成片必须再转一次：
  `ffmpeg -i in.mov -vf "scale=1080:1920" -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4`
  需要叠在口播上时保留 mov 的 alpha，用 `overlay` 叠到人像/卡片段。

## 开工 SOP（长期维护项目）

1. **确认 skill 与上游组件在位**：本目录 `upstream/` 子技能齐全；缺组件先补，不裸写。
2. **查环境**：node v22 / npm / pnpm 可用；代理 `127.0.0.1:17890`；npm 走 `npmmirror`；浏览器用本机 Chrome（见停止条件）。
3. **搭项目骨架**：独立目录长期维护，`pnpm install --ignore-scripts` 锁依赖；`entry.ts` / `Root.tsx` / 组件目录结构固定，便于下条片复用。
4. **备素材**：真实界面截图、官方 logo 原件、产品静帧先备齐作为 props；动画只做运动层，不用生成图凑"实拍感"。
5. **出片**：低难度动作先走开放型创作；需要精确走位/对齐的进 Remotion Studio 手控关键帧。

## 出片规范（与军团4 现有产线对齐）

- 画幅 **1080×1920 / 30fps**（与 `post_v2.py` 一致，避免二次缩放）。
- 动效段只做 **B 面**，时长 2–4s，一镜一个信息点，不堆特效。
- 片内不烧任何 "AI 生成" 字样；AIGC 声明只在抖音发布页勾选。
- 渲染完必须过两道：帧连续性（`probe_motion_continuity.py` 或目检无闪烁）+ 与语音节拍对齐（段落起点落在句首 0.1s 内）。

## 案例技法库

- **找参考动画**：先在对标账号/素材站找同类型动效，拆节拍、机位、缓动曲线，再落到组件；不要凭空拍动作。
- **开放型创作 vs 精细控制**：低难度、氛围型动作走开放生成即可；需要精确走位、对齐、卡点的镜头，进 Remotion Studio 手控关键帧。
- **提前备图**：先备齐静帧/界面截图/logo 原件作为 props，动画层只负责运动，减少抽卡式返工。
- **手绘动画两法**：简单线稿走 SVG 路径描边（draw-on / stroke reveal）；复杂线稿走遮罩显现（mask wipe）。细节见 `upstream/pixel2motion/references/reveal-patterns.md`。
- **无参考时**：先和 AI 把观点表达捋清楚（一镜一个信息点），再落组件；需求没表达清之前，不纠结提示词措辞。
- **地图动画**：候选新场景，接高德地图 API 做区位/覆盖航线动画；与现有 `threejs-earth-render` 的地球航线不重复。
- **透明底片段**：需叠在人像/卡片段时出带 alpha 的 mov，保留通道后用 ffmpeg `overlay` 叠层；直发抖音再转 h264。
- **P3 高频原语**：印章落定、状态卡错峰、光标点击、评级归档四个 props 化原语已落 `examples/biz-scenes/components/`，串场演示 `PrimitivesDemo`；props 与未复刻清单见 `references/p3-primitives.md`。

## 开源上游选型目录

本地 `upstream/` 7 个组件覆盖不了的通用文字动效、转场、着色器、界面演示与整片模板，去开源社区挑；已核实清单分 A 可接入 / B 仅参考 / C 待复核三档，含星标、许可、依赖与接入方式，见 `references/open-source-catalog.md`。

- 优先 A 档：**Remocn/remocn**（935 MIT 组件，文字/转场/着色器/界面模拟）、**remotion-kinetic-kit**（钩子句/痛点/权益卡原语）、SwiftClip / RenderComp / remotion-scenes（MIT 模板与场景）。
- B 档（非商用或无 LICENSE）只看思路不搬源码：anything2explainer、reactvideoeditor/remotion-templates、remotion-bits。
- 取用纪律：上游依赖与整仓 TSX 不进军团仓库；出片时克隆到临时项目挑组件落本地，保留出处与许可署名。

## 建模质量观

Remotion 成片差距不只是代码水平，还包括审美与导演节奏（运镜、缓动、节拍对齐）。环境或约束类问题，优先在提示词里把需求、参考、边界讲清，用约束兜底；不要反复折腾环境当解法。

## 调用方式

```powershell
$env:HTTP_PROXY='http://127.0.0.1:17890'; $env:HTTPS_PROXY='http://127.0.0.1:17890'
$env:NPM_CONFIG_REGISTRY='https://registry.npmmirror.com'
& 'C:\Program Files\Git\bin\bash.exe' -lc "cd /f/tmp/vm && bash <skill_dir>/upstream/ruler-progress-render/scripts/render_ruler_progress.sh /f/tmp/vm/work /f/tmp/vm/out/ruler.mov"
```

或直接用 Remotion 渲染指定 composition（自定义 props、h264 直出）：

```powershell
npx remotion render <CompositionId> out/x.mp4 --codec h264 --width 1080 --height 1920 --fps 30 --props props.json
```

## 停止条件

- `npm install` 连续两次失败 → 停，先查镜像/代理，不要反复重试刷日志。
- Remotion 首次渲染要下 Chrome Headless Shell（几十 MB），下载超 10 分钟未完成 → 停，改 `--browser-executable` 指向本机 Chrome。
- 渲染出的画面出现闪烁/抖动/文字错位 → 判为确定性缺陷，改代码，不许靠后期稳像糊过去。
- 一个动效段渲染超过 5 分钟 → 降 `--scale`/降帧率或拆镜，不许无限等。

## 与旧结论的关系

- 这条路线**不产生**人像、不产生口型，所以不受 `h3-digital-human` 的音画铁律约束；但它输出的片段一旦叠进人像段，仍然要过 `sync_gate.py`。
- 之前认定"没有现成 skill 能零成本替本地 H3 链"依然成立：Vibe Motion 补的是 B 面动效，不是 A 面人像。