# 开源 Remotion / 动效组件选型目录

> 核实日期：2026-12-11，经 GitHub API 实测星标、许可证与仓库存在性。
> 用途：补本地上游 7 个组件之外的通用文字动效、转场、着色器、界面演示与整片模板缺口。
> 纪律：军团仓库只沉淀选型目录与判据；上游 `node_modules`、整仓 TSX、演示素材**不入库**。真正出片需要时再按本目录克隆到临时项目，挑所需组件源码落本地项目，并保留出处与 LICENSE 署名。

## 一、先判许可与接入边界

| 档位 | 含义 | 可做 |
|---|---|---|
| A 可直接接入 | MIT / Apache-2.0，纯 Remotion 本地渲染，不强制付费服务 | 可克隆、挑组件源码落本地工程；Apache 保留 NOTICE 署名 |
| B 仅参考 | 非商用自定义许可、未标 LICENSE（默认全版权）、许可不清 | 只看结构与工序思路，**不整包复制源码/资产**进军团仓库 |
| C 待复核 | 来自榜单/聚合站，owner 或许可尚未经 API 核实 | 纳入前必须先 `git ls-remote` 核实存在 + 读 LICENSE 定档 |

商用红线：MIT / Apache-2.0 可商用；CC BY 4.0 商用须保留署名；自定义非商用、无 LICENSE 的一律只参考思路。所有候选最终都走本机 node 逐帧渲染，不接云端生图生视频、不调付费配音/生图 API；上游若依赖远程 MCP/CDN，只取离线可用部分。

## 二、A 档：可直接接入

### 1. Remocn/remocn（体量最大的组件注册表，优先补文字/转场/着色器缺口）
- 仓库：https://github.com/Remocn/remocn ｜ 2,160★ ｜ MIT ｜ 默认分支 main
- 官网/目录：https://remocn.dev/docs/components ｜ 插件文档：https://remocn.dev/docs/getting-started/plugin
- 形态：shadcn 式注册表，935 个 MIT 许可 Remotion 组件；带 agent skill、Claude Code 插件、免费托管 MCP。
- 覆盖类别：
  - 文字动效：`blur-reveal`、`kinetic-center-build`、`line-by-line-slide`、`scale-down-fade`、`short-slide-right` 等
  - 转场：`shader-swirl`、FlashCut / LightSweep 类
  - 背景与着色器：`shader-simplex-noise`、`shader-mesh-gradient`、`shader-voronoi`、`shader-metaballs`、`shader-god-rays`、`shader-color-panels`、`shader-warp`、`shader-smoke-ring`
  - app-screen 界面模拟、图标、整套完整模板（发布片/更新日志/社交短片）
- 接入方式：
  - 装 skill：`npx skills add Remocn/remocn`
  - 逐组件拉源码进本地工程：`npx shadcn@latest add @remocn/<component-name>`
  - 插件：`/plugin install remocn --marketplace Remocn/remocn`（含 skill + MCP 工具，二选一即可）
- 依赖：Remotion 前置；组件源码经 shadcn CLI 落本地仓库。MCP 是可选远程索引，不绑付费配音/生图。
- 备注：本地上游缺的通用文字弹出/逐行/数字感动效、转场、着色器氛围，优先从这里挑。
- 可达性（2026-12-11）：文档站 https://remocn.dev/docs/components 与仓库 raw registry.json 均 200；组件不整仓入库，出片时按需 `npx shadcn@latest add @remocn/<name>` 拉源码到本地工程。

### 2. Vincentwei1021/video-shotcraft（镜头卡 + 节奏 + 声音设计管线）
- 仓库：https://github.com/Vincentwei1021/video-shotcraft ｜ 26,465★ ｜ Apache-2.0
- 形态：AI 视频 skill，124 张镜头配方卡、150 个动效预览、beat sync、声音设计、Motion Workbench、剪映（CapCut CN）导出。
- 本地关系：与军团 `promo-film` 同源/已纳入本地体系，**不重复克隆**；需要镜头卡、卡点与声音设计判据时回看该仓库。

### 3. Alexwtlf/agentic-product-demo（产品演示 Remotion 工程）
- 仓库：https://github.com/Alexwtlf/agentic-product-demo ｜ 413★ ｜ MIT（API 曾标 NOASSERTION，实读 LICENSE 为 MIT）
- 形态：产品 walkthrough 演示片结构；可作产品演示片的分镜与组件组织参考。

### 4. zz41354899/SwiftClip（生产级模板包）
- 仓库：https://github.com/zz41354899/SwiftClip ｜ 49★ ｜ MIT
- 形态：30 个生产就绪 Remotion 模板。

### 5. RenderComp/free-remotion-templates（免费模板包）
- 仓库：https://github.com/RenderComp/free-remotion-templates ｜ 29★ ｜ MIT
- 形态：50 个 MIT 许可 Remotion 模板。

### 6. lifeprompt-team/remotion-scenes（场景组件）
- 仓库：https://github.com/lifeprompt-team/remotion-scenes ｜ 80★ ｜ MIT
- 形态：可复用场景组件集。

### 7. diegolopezislas13-jpg/remotion-kinetic-kit（轻量口播 B 面原语）
- 仓库：https://github.com/diegolopezislas13-jpg/remotion-kinetic-kit ｜ 5★ ｜ MIT ｜ npm：`remotion-kinetic-kit`
- 场景原语：`TwoLineScene`、`BigStatementScene`、`IntroLineScene`、`BenefitCard`
- 入场 hook：`useKineticIn`、`useKineticInX`、`useCardIn3D`（弹簧模糊/缩放/位移入场）
- 转场：`FlashCut`（色彩脉冲擦除）、`LightSweep`（径向柔光扫过）
- 氛围辅助：`Backdrop`（深蓝渐变 + 胶片颗粒）、`DriftGlow`（慢漂背景光晕）、`IntroZoom`（首帧轻推近）、`ProgressBar`、`StepDots`
- 备注：体量轻，适合口播 B 面的钩子句、痛点、编号权益卡。
- 本地固化（2026-12-11）：源码与 LICENSE 已落 `upstream/remotion-kinetic-kit/`，含本地接入说明；业务串法样例见 `examples/biz-scenes/KineticHook.tsx`。

## 三、B 档：仅参考方法论（不搬源码）

### 8. Vincentwei1021/anything2explainer（讲解片管线，非商用许可）
- 仓库：https://github.com/Vincentwei1021/anything2explainer ｜ 4,036★ ｜ 自定义许可：非商业免费，商用需向作者授权
- 形态：中英文 Remotion 讲解片，1280×720 / 30fps H.264；流程含调研、旁白、分镜、镜头代码、QC 报告；4 个人工检查点（scope / narration / voiceover / 前 30 秒）。
- 可用部分：只借鉴"分章构建 + 检查点卡点 + QC 报告"工序；**不复制源码与资产**。

### 9. reactvideoeditor/remotion-templates（未标 LICENSE）
- 仓库：https://github.com/reactvideoeditor/remotion-templates ｜ 318★ ｜ 仓库无 LICENSE（默认全版权）
- 形态：81 个单文件场景组件，9 类。
- 可用部分：拆看场景分类与单文件组织思路；不整包复制进军团仓库。

### 10. av/remotion-bits（许可未标）
- 仓库：https://github.com/av/remotion-bits ｜ 526★ ｜ 无 LICENSE 标注
- 形态：Remotion 动画组件与工具集。先评估结构，落地前补核许可。

## 四、C 档：待复核（纳入前先核存在与许可）

- **marwanenoudouar10/motion-explainer**：Remotion 旁白讲解片全管线（调研/事实核查/配音/分章构建/字幕/音效/QA/渲染），工序来自一部 2.5 分钟 17 章成片。待核仓库与许可。
- **BrewReel**：brief → 1080×1920 竖屏 promo；LLM 只写 storyboard JSON，打包 Remotion 组件负责排版/动效/音乐/渲染。待核仓库与许可。
- **z-motion-video**：中文稿 → story.json（每页选模板 + 屏幕字 + 口播）→ 套风格排版、配音对轴、snap 截图自检、verify 核对；科普/产品/教程/数据解读方向。GitHub 未检索到对应仓库，可能私域或在其他平台，待定位。
- **RemotionUI**：生产级 motion 组件 + CLI/docs 预览 + AI agent 索引；源码 owner 待核（`Dey-Sumit/remotionui.dev` 仅 0★ 文档镜像，非本体）。
- **聚合清单**：https://claudemotion.design/zh/claude-animation-skills 列 41 个 GitHub 开源 skill（34 MIT / 6 Apache-2.0 / 1 CC BY 4.0 需署名）；逐条纳入前按 C 档复核。
- **LottieFiles motion-design-skill**：节奏/缓动/编排原则类，非 Remotion 专属；可作动效判据参考。

## 五、与本地既有能力的分工

| 本地技能 | 引擎 | 职责 | 与本目录关系 |
|---|---|---|---|
| `promo-film` | Remotion / 本机零积分 / HTML 三腿 | 124 镜头卡、BGM 拍点卡位、声音设计、逐帧验收 | video-shotcraft 同源，镜头卡判据已在本地 |
| `hyperframes-video` | HTML 时间轴 | 脚本 JSON → HTML 动画 → 确定性 MP4 | 非 Remotion，不在本目录重复 |
| `brand-film-motion` | HTML + GSAP | 15s 品牌片/能力展示片 | 非 Remotion，不在本目录重复 |
| `vibe-motion-remotion`（本技能） | Remotion / React / Three.js | B 面动效组件与代码渲染 | 本目录为其补上游候选 |

## 六、出片取用流程

1. 先在本地 `upstream/` 7 个组件与 `examples/biz-scenes/` 里找；覆盖不了再从 A 档候选挑。
2. 代理 `127.0.0.1:17890`、npm 镜像 `https://registry.npmmirror.com`；克隆到临时项目，不在军团仓库拉依赖。
3. 只挑所需组件源码落本地工程，记录出处仓库与许可；MIT/Apache 保留署名，CC BY 保留署名页。
4. 落地前再过本技能三铁律：代码渲染非 AI 生视频、确定性帧禁 `Math.random()`、真实素材禁拼假 logo。
