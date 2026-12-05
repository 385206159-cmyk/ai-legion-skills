---
name: anti-ai-slop
description: 页面/海报/落地页/APP 界面「不像 AI 做的」硬规则与自动体检。用户要做任何新页面、改现有页面、觉得界面丑/土/像模板，或要求审版式时使用。含 Hallmark Floor 16 条、批量清理清单与可复跑的 sloplint 检测脚本。
---

# 反 AI 味（Anti-AI-Slop）

来源：GitHub 两个月榜项目本地化 — `Nutlope/hallmark`（Floor 16 条 + sloplint）与 `pbakaus/impeccable`（craft floor / 命令集）。规则本体在 `F:\cc\products\design-skills\`，本 skill 只装可执行的判定与改法。

## 什么时候用
- 新建页面、改版式、用户说「哪有人这么排版」「太土」「像模板」「一股 AI 味」。
- 出图前审版式（海报、详情页、封面）。
- 改完必须跑一次体检，拿 FAIL 数当验收证据。

## Floor：不通过不算交付（16 条，逐条可判）
1. 颜色和字体只走 `:root` token，正文里不写死色值/字体名。
2. 禁用 `transition: all`；不动画 `width/height/top/left`（只动 transform/opacity）。
3. 标题里不塞一个斜体词。
4. `html,body{overflow-x:clip}`；不用 hidden，不用 100vw。
5. 图片网格轨道用 `minmax(0,1fr)`；大标题带 `overflow-wrap:break-word;min-width:0`。
6. 每个可交互元素有 `:focus-visible`，且即时出现。
7. 每个动画有 `prefers-reduced-motion: reduce` 兜底；关脚本内容仍可见。
8. 不编造数字、证言、客户 logo 墙、案例数。
9. 标题上方不许有 eyebrow 小标签；不许全大写小字标签、不许 letter-spacing 拉开的小字。
10. 不许用中点（·）把一串信息拼成一行；不许箭头粘在链接文字上；不许装饰性状态圆点。
11. 不许紫蓝渐变、卡片套卡片、emoji 当图标、手绘浏览器/系统窗口。
12. hero 的标题、一句话、主操作在 1280×800 不滚动就可见。
13. 一屏约 80 字；hero 只有标题+一句话+按钮。
14. 容器封顶居中：1920 下加宽的是留白，不是正文宽度。
15. CSS 第一行留印记注释（版本/主题/批评行）。
16. 交付前跑 `sloplint`，FAIL 清零。

## 我们项目最高频的七宗罪（改法）
- **中点串**（`A · B · C`）：拆成换行/分栏/细线；一行最多一个点。
- **eyebrow**（标题上那行小字，如 `VIRAL CLONE / 筷子式爆款复刻`）：删掉，标题自己说清。
- **全大写 + 拉字距的英文标签**：改句首大写、正常字距。
- **装饰性状态点**（`<span class="dot"></span>`）：删；只有真·在线态才用点，且只用一个。
- **卡片套卡片**：外层做分区（标题+细线），内层才是卡。
- **空态占位**（"读取中…"占半屏）：空就折叠，有数据再展开。
- **纯 `#000` 背景 / 紫蓝渐变**：底色往主色相偏一点（如 `#0e0d0c`）。

## 跑体检
```powershell
powershell -File <skill-dir>\scripts\lint.ps1 -Target 'F:\cc\products\_dsh_home\legion\ui.html'
```
输出：FAIL/WARN 按规则聚合；`48` 是 token 化（存量页面一次性改造项，不阻塞小改）；`54/63/67` 是文案层 AI 味，随改随清。

## 交付口径
版式类交付必须带：改动前 FAIL 数 → 改动后 FAIL 数 → 还剩哪几条没修、为什么（存量 token 化/需重写）。
