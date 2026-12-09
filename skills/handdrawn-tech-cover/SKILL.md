---
name: handdrawn-tech-cover
description: 手账/便利贴/撕纸风格的科技教程封面生成器（复刻「木子不写代码」视觉语言）。当需要给教程类短视频做封面、要「手账风」「便利贴风」「撕纸大字封面」、要给置顶系列做统一辨识度封面，或嫌封面太像 AI 模板/太廉价时使用。产出 1280×720 PNG，同一套纸+同一支笔，系列可批量换字。
---

# 手账风科技教程封面

## 什么时候用
- 教程/科普长视频要封面，尤其做成系列（置顶几条要长得像"同一本笔记本"）
- 用户说：手账风、便利贴、撕纸、大字封面、像某某博主的封面
- 已有封面被评价"太 AI 味/太模板/不像人手做的"

## 视觉规范（硬约束，破了就廉价）
1. **只允许 3 个色相**：黑 `#171410` / 红 `#c8231f` / 黄 `#ffe45c`，其余只用纸色 `#e6d9bf~#f3ead6` 和米白 `#fcf8ef`
2. **字阶三档**：英文/产品名约画高 22%（最粗、`letter-spacing:-2~3px`、斜 `-4°~-5°`、`skewX(-4°)`）；中文两行同尺寸（约 15%），一行红一行黑
3. **便利贴必须写"我会讲哪几件事"**，4–7 字/张，带 1–6 编号 —— 这是信息密度承诺，不是装饰
4. **人像**：右下或右中，真人抠像（去背 PNG），半身，手势指字，眼神看标题。没有真人图就留虚线占位框，别用 AI 生成人脸冒充
5. **手绘感**：大字必须挂 SVG 抖动滤镜（`feTurbulence` + `feDisplacementMap`，scale 2–3），否则是"打印字"不是"手写字"
6. **左下三勾**：全程拆解 / 图解+案例 / 看完就能用（可换自己的三条承诺）

## 怎么用
```powershell
# 1) 改模板里的文字（GEO / 零基础 / 终极教程 / 6 张便利贴 / 三个勾）
notepad F:\cc\products\ai-legion-skills\skills\handdrawn-tech-cover\templates\cover_handbook.html

# 2) 渲染（需要本机 Edge 调试口 9223 已开）
cd F:\cc\products\_dsh_home\worker
$env:CDP_PORT='9223'
& 'F:\cc\products\_dsh_home\tools\node-v22.23.2-win-x64\node.exe' ^
  'F:\cc\products\ai-legion-skills\skills\handdrawn-tech-cover\scripts\shot_html.js' ^
  '...\templates\cover_handbook.html' '...\out\cover_xxx.png' 1280 720
```

想批量：把模板复制成 `cover_<选题>.html`，只改文字节点，逐张渲染。同一批封面必须用同一个模板文件，只换字。

## 验收（三条，缺一不算过）
1. 缩到 336×190（抖音作品卡尺寸）时，主标题仍能一眼读完
2. 画面色相 ≤3（用取色器抽查，出现第四个色相就改）
3. 人像手势指向主标题，不是指向空处

## 已知坑
- `@font-face` 引本地字体必须写 `file:///C:/Windows/Fonts/xxx.ttf`，相对路径不生效
- 撕纸边缘靠 `clip-path: polygon(...)`，节点越多边缘越自然；少于 8 个节点会像切歪的矩形
- 卡片位置要避开人像栏（右侧 300px 留白），否则被人物压掉
- 渲染脚本用 CDP 新开页，不会抢用户正在看的窗口；渲染完自动关闭

## 配套
- 视频主体（不是封面）走 `hyperframes-video`：脚本 JSON → HTML 动效 → MP4
- 风格来源与参数推导见 `ai-legion-skills/docs/22-木子不写代码视频风格拆解.md`
