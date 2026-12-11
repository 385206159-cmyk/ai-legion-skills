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

## 边界

- 组件只做运动层；真实界面、客户 logo、产品截图仍须用原件（见 SKILL.md「真实素材」铁律）。
- 片段时长 2–4s、一镜一个信息点；叠进人像段后仍要过 `sync_gate.py`。
- `node_modules` 不入库；出片时在长期维护项目里 `pnpm install --ignore-scripts` 后渲染。
