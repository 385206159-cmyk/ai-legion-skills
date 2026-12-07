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

## 本机环境（DESKTOP-E82BS6A，实测）

- node v22.23.2 / npm 10.9.8 / pnpm 12.23.0 / git 2.55 —— 都已可用。
- bash 必须走 `C:\Program Files\Git\bin\bash.exe`（PowerShell 跑不了上游 .sh）。
- 网络：GitHub 与 npm 都要代理。每次调用前设：
  `$env:HTTP_PROXY='http://127.0.0.1:17890'; $env:HTTPS_PROXY='http://127.0.0.1:17890'; $env:NPM_CONFIG_REGISTRY='https://registry.npmmirror.com'`
- 上游脚本默认出 **ProRes 4444 .mov（带 alpha）**，体积大、不能直接发抖音。要成片必须再转一次：
  `ffmpeg -i in.mov -vf "scale=1080:1920" -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4`
  需要叠在口播上时保留 mov 的 alpha，用 `overlay` 叠到人像/卡片段。

## 出片规范（与军团4 现有产线对齐）

- 画幅 **1080×1920 / 30fps**（与 `post_v2.py` 一致，避免二次缩放）。
- 动效段只做 **B 面**，时长 2–4s，一镜一个信息点，不堆特效。
- 片内不烧任何 "AI 生成" 字样；AIGC 声明只在抖音发布页勾选。
- 渲染完必须过两道：帧连续性（`probe_motion_continuity.py` 或目检无闪烁）+ 与语音节拍对齐（段落起点落在句首 0.1s 内）。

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