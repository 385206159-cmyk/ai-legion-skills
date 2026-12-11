# P3 补齐 Remotion 原语（v4 配方高频缺口）

对照 `viral-edit-creed/references/motion-recipe-index.md` 的 23 配方覆盖表，把本地 Remotion 腿此前只有思路、没有现成组件的高频动效补成 props 化原语。全部位于 `examples/biz-scenes/components/`，竖屏 1080×1920 / 30fps，确定性帧（无 `Math.random`、无计时器），中文字体栈离线可用。

串场演示：`examples/biz-scenes/PrimitivesDemo.tsx`（Composition `PrimitivesDemo`，300 帧，四段各 75 帧），在 Remotion Studio 逐段预览。

## 原语清单

| 组件 | 文件 | 对应配方 | 职责 | 主要 props |
|---|---|---|---|---|
| `StampSeal` | `components/StampSeal.tsx` | 3 印章/核验落定 | 印章回弹落定 + 双圈扩散反馈 | `label` `sub` `tone`(red/gold/green) `delay` `size` |
| `StatusCardStack` | `components/StatusCardStack.tsx` | 11 警示/多状态卡、12 总结卡主次高度 | 多卡错峰堆叠，主卡更高更亮，次卡矮；左侧状态色条 | `items[{title,sub?,tone?}]` `stagger` `width` |
| `CursorClick` | `components/CursorClick.tsx` | 13 光标点击与状态切换 | 光标滑入目标 → 点击脉冲环 → 按钮未激活态翻到激活态 | `targetLabel` `offText` `onText` `delay` |
| `RatingRow` | `components/RatingRow.tsx` | 9 评级落位与结论归档 | 评分段逐项错峰点亮，结论条后滑入归档 | `label` `score` `max` `conclusion` `delay` |

## 复用方式

在新片的 Composition 里直接引组件，把文案/状态走 props 传入；动画时序由 `frame - delay` 算出，换文案不补帧：

```tsx
import { StampSeal } from "./components/StampSeal";

<StampSeal label="已核验" sub="VERIFIED" tone="green" delay={6} />
```

- `StatusCardStack` 的 `tone`：`good` 绿 / `warn` 琥珀 / `bad` 红 / `neutral` 灰蓝；首张自动为主卡。
- `RatingRow` 的 `score` 超出 `max` 会被夹到 `max`；`conclusion` 不传则不渲染归档条。
- 状态色、尺寸、错峰间隔均为 props 或组件内常量，改一处即可复用到别的片。

## 本轮未复刻（B 档思路，需要时再补）

连线节点图（配方 8）、正负面心形变化（10）、标签归档与完成数反馈（17）、参数控件与预览同步（18）、设置界面状态驱动（21）、文件扫描逐项检查（22）、编排表扫描确认（23）。这些要么需真实截图/真组件界面，要么属思路层，不在高频 B 面动效范围。

## 本机校验记录（2026-12-11）

- 环境：node v22.23.2 / npm 10.9.8 / Remotion 4.0.438 / React 19；浏览器走本机 Chrome（`--browser-executable`），未拉 Headless Shell。
- `tsc --noEmit` 通过；`PrimitivesDemo` 抽帧 30 / 105 / 180 / 195 / 255 / 270 目检：印章落定扩散、状态卡主次错峰、光标点击翻转+脉冲、评级 4/5 段点亮+结论归档条均正常，无豆腐块、错位、文字溢出。
- 既有三条业务样例（`SeoRank` f80 / `GeoCite` f90 / `WeChatService` f120）在同一新依赖链上抽帧复核通过：排名榜高亮、AI 问答混色、微信消息错峰时序均正常，中文无豆腐块、无错位溢出；`WeChatService` 上半空白为消息错峰入场中的正常时序，非缺陷。
- 闪烁风险由确定性帧保证（组件内无 `Math.random`、无计时器）；叠进成片后仍需过帧连续性与节拍对齐闸门。
- `KineticHook.tsx` 是未挂进 Root 渲染链的上游 hook 参考样例，已在 `tsconfig.json` `exclude`，不参与本工程编译；离线使用前需把上游 `shared.tsx` 的 Google 字体换成本地 `staticFile` 字体。

## 边界

- 组件只做运动层；真实界面、客户 logo、产品截图仍须用原件（见 SKILL.md「真实素材」铁律）。
- 片段时长 2–4s、一镜一个信息点；叠进人像段后仍要过 `sync_gate.py`。
- `node_modules` 不入库；出片时在长期维护项目里装依赖后渲染。
