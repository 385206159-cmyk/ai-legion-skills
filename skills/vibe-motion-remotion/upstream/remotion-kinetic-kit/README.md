# remotion-kinetic-kit（本地固化副本）

## 出处与许可

- 上游仓库：https://github.com/diegolopezislas13-jpg/remotion-kinetic-kit （package.json 内 repository 指向 fork `starkweb67-wq/remotion-kinetic-kit`，同一代码）
- 许可证：**MIT**（见本目录 `LICENSE`，Copyright (c) 2026 Diego Emanuel López Islas），可商用，须保留版权与许可声明。
- 固化日期：2026-12-11。本目录只取可复用原语与参考工程，不含 `node_modules`。
- 上游原始说明另存 `README-upstream.md`。

## 这个库解决什么

口播 B 面里最常用的"钩子句 / 痛点句 / 编号权益卡"原语，外加入场 hook、转场和氛围层。全部由 `frame/fps/props` 算出，无 `Math.random()`，符合本技能确定性帧铁律。

## 导出清单（`shared.tsx`）

### 场景原语
| 组件 | 用途 | 关键 props |
|---|---|---|
| `TwoLineScene` | 钩子/价值句：白行 + 蓝行双行大字 | `line1` `line2` `tint?` `fontSize?` `fontFamily?` `fontWeight?` |
| `BigStatementScene` | 痛点重锤句（比 IntroLine 更重） | `children` `tint?` `fontSize?` |
| `IntroLineScene` | 单句居中引言 | `text` |
| `BenefitCard` | 编号权益卡（序号 + 文案 + 步骤点） | `text` `index` `total` `fontSize?` |

### 入场 hook（返回 style 对象，展开到元素上）
| Hook | 动作 | 参数 |
|---|---|---|
| `useKineticIn(delay=0, distance=26)` | 模糊 + 缩放 + 上移的焦点拉入场 | delay 帧、上移距离 px |
| `useKineticInX(delay=0, direction="left", distance=50)` | 侧向滑入，用于偏置布局 | 方向 left/right |
| `useCardIn3D(delay=0, direction="left", distance=70)` | 透视翻卡入场，更"设计感" | 方向 left/right |

### 转场 / 氛围 / 声音
- 转场：`FlashCut({at})` 色彩脉冲擦除（只在大节拍点用）；`LightSweep({at})` 居中柔光呼吸。
- 氛围：`Backdrop({tint?})` 深蓝渐变 + 颗粒；`DriftGlow()` 慢漂光晕；`IntroZoom({children})` 首帧轻推近；`ProgressBar({total})`；`StepDots({total,current})`。
- 声音：`RiserSound({src,durationInFrames})`、`CameraFlashSound({src,at})`、`BackgroundSong({src,from,durationInFrames})`。`src` 指向 `/public` 自备免版税音效，库内未捆绑任何音频。
- 常量：`NAVY` `NAVY_2` `BLUE` `FPS=30`。

## 接入步骤（在既有 Remotion 工程里）

1. 依赖对齐：上游用 remotion 4.0.489 / react 19.2.3；本地工程现锁 4.0.438，接口兼容，接入前 `npx remotion upgrade` 或保持同大版本即可。
2. 把 `shared.tsx` 复制到工程组件目录，按相对路径 import：
   ```tsx
   import { TwoLineScene, BenefitCard, useKineticIn, FlashCut, DriftGlow } from "./shared";
   ```
3. 场景在 `Root.tsx` 注册：1080×1920 / 30fps，单镜 2–4s（60–120 帧）。
4. 真实素材规则不变：客户 logo、产品界面必须用原件；本库只提供运动层与排版。

## 离线与依赖注意

- 字体：`shared.tsx` 顶部经 `@remotion/google-fonts` 拉 Playfair Display / Inter。离线或内网渲染时，把这两处 `loadFont` 换成本地 `staticFile` 字体，避免首帧缺字。
- 音效：三个声音组件的 `src` 必须自备免版税素材放 `/public`；不要在 props 里留空字符串导致 Audio 报错。
- 上游 `package.json` 还带 `@remotion/tailwind-v4` 与 `tailwindcss`，本目录原语未直接使用 tailwind 类，接入时不强装。

## 参考工程

- `DemoReel.tsx`：上游把钩子 → 痛点 → 权益卡 → 收尾串成一条样片的编排示例。
- `Root.tsx`：上游 composition 注册示例。
