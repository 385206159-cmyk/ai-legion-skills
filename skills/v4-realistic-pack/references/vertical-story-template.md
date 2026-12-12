# 竖版 story 编写指引（v4 写实包装 Cairo 腿）

> 配套骨架：同目录 [`story_vertical_template.py`](story_vertical_template.py)（复制到 vendor 工程改名 `story.py` 后填）。
> 区域划分 / 字号 / 安全区硬规则：[`vertical-9x16.md`](vertical-9x16.md)；接入步骤与命令链：[`engine-onboarding-checklist.md`](engine-onboarding-checklist.md)。
> 合规：vendor 引擎源码与本骨架运行产物不入库；本指引与骨架模板入库分发。

## 1. 每期落地流程

1. `python prep.py` 抽音轨 + ASR，读 `_work/timeline.txt`（逐字时间线，锚点与字幕原文都照抄这份，含识别错字）。
2. 复制 `story_vertical_template.py` → vendor `_工程代码\story.py`。
3. 替换所有 `w('<识别词>')` 占位为 `timeline.txt` 里的真实连续字；替换文案 / 素材名 / 颜色。坐标字号一般不动。
4. `python make.py build`：自动校验每个锚点在识别文本里命中（查不到直接报错），写 `_work/meta.json`。
5. `python make.py preview <时间点>` / `sheet` 抽帧目检；身后字区间先跑 `make.py matte` 出遮罩。
6. `python make.py dry` 逐帧试跑 → `python make.py final 2` 出成片。

## 2. 四模式段落骨架（竖版坐标带）

| 段 | 注册层 | 竖版位置 | 骨架要点 |
|---|---|---|---|
| H 钩子 | `BEHIND` + `FRONT` | 大字 y1080/1180；单卡 y980–1200 | 身后大字逐字砸下 + 下方单张卡 + 顶部小标；前 3 秒排 3 个可见变化点（卡飞入 / 大字入场 / 闪白） |
| A 口播卡片 | `FRONT` | 卡片带 y950–1150，单卡宽 880 | 卡压人物空侧；同侧压暗走卡片带上方渐变，不画左右 scrim |
| B 讲解板 | `BOARDS` | 全屏深色板；标题 y220 起；条目 y360 起纵向排 | 竖版最多 2 块、每块 3–6s；条目卡宽 880；人像小窗置板内右下，不压字幕 |
| C 身后字 | `BEHIND`（可带 `FRONT` 点缀） | 上方白字 y1080；主大字 y1180，150–230 号、≤6 字 | RVM 遮罩把人物盖回字上；全片 2–3 次、间隔 ≥6s |

- 字幕由引擎按 `config.LINES` 自动画在 y1500–1720，`story.py` 不要自己画字幕。
- 底部 220px（y1720–1920）永远放空，抖音 UI 会吃。

## 3. 常用组件签名备忘（实测自 vendor reel_head）

> 颜色传引擎常量：`YEL / WHITE / BLUE / GREEN / RED / GREY / CHIP / INK / BUB / MUTED`。
> 时间函数：`P(t,t0,d)` 0→1 缓入；`cl` 截断 0–1；`po3 / pi2 / expo / eback / bell / eio / po3` 缓动；`mix(a,b,p)` 混色。

| 组件 | 签名（c 为首参） | 用途 |
|---|---|---|
| 锚点 | `w(p, after=0.0)` | 取识别词时刻；同词多次出现用 `w('词', after=某锚点)` 取后面那次 |
| 身后大字 | `bigword(c, s, x, y, size, col, t, t0, t1=None, style='chars', align='l', stg=0.06, sh=0.75)` | `style`: `chars` 逐字 / `slam` 砸落 / `v4`；`align='c'` 时 x 为水平中心、y 为视觉中线 |
| 标题/正文 | `text(c, s, x, y, size, col, a=1.0, align='l')`；`mono(c, s, x, y, size, col, a=1.0, align='l')` | 中文用 `text`，英文小标用 `mono`（等宽） |
| 卡片 | `dcard(c, x, y, w_, h_, a=1.0, r=22, border=None, lw=1.0, fill=DARK)` | 圆角深底卡；`rr(c,x,y,w,h,r)` + `src(c,col,a); c.fill()` 画色条 |
| 进出场 | `begin(c, cx, cy, sc=1.0, dx=0, dy=0, rot=0)` / `end(c, a)` | 卡片缩放/位移包裹层，成对用 |
| 胶囊 | `chipx(c, s, x, y, size, a=1.0, dotc=None, fill=DARK, fg=WHITE, sc=1.0)`；`pop_chip(c, s, x, y, size, t, t0, ...)` | 静态胶囊 / 按时刻弹入胶囊 |
| 序号徽标 | `numbadge(c, n, x, y, a=1.0, fill=INK, fg=YEL, s=1.0)` | B 板条目序号 |
| 文件胶囊 | `file_chip(c, x, y, name, col, a=1.0, sc=1.0)` | 流程段文件名 |
| 截图/素材窗 | `shot(c, name, x, y, w_, a=1.0, lab=None, col=YEL, rot=0.0, sc=1.0, play=None)`；`win(c, surf, cx, cy, wd, a=1.0, ...)` | 静态图 / GIF 片段窗 |
| 顶标（B 板） | `header(c, t, t0, en, zh, num=None)` | 板内英文小标 + 中文标题 |
| 印章 | `astamp(c, s, x, y, size, col, rot, p, a=1.0, fill=None)` | 斜盖红/黄印章 |
| 图标 | `arrow / check_icon / ring / dot / heart / avatar / cursor / star ...` | 见 reel_head 定义段 |
| 注册 | `BEHIND.append((起,止,fn))` / `FRONT.append((起,止,fn))` / `BOARDS.append((起,止,fn,('英文标','中文标')))` | 层归属见第 2 节 |
| 事件 | `sfx(时刻, 种类, 音量)`；`shake(时刻, 幅度)`；`flash(时刻, 色, 强度, 衰减)`；`pill(t0,t1,row,col,en,zh)` | 音效 / 震屏 / 闪白 / 顶部胶囊 |

## 4. 已知横版残留（正式期按需覆盖，勿照搬上游示例像素）

上游示例 `story.py` 全是横版 1920×1080 坐标。引擎层组件函数坐标无关（位置尺寸由 story 传参）；下列默认值 / 常量分两类：

### 4.1 已改为竖版默认值（`reel_head.py`，不传参即落竖版）

- `left_scrim(c, a, x1=360)`：左侧压暗渐变到 x=360；`right_scrim(c, a, x0=720)`：右侧从 x=720 压暗。竖版卡片带一般走顶部渐变，左右 scrim 仅在人物偏侧时调用并传参。
- `top_scrim(c, a, y1=1150)`：身后字压暗渐变下缘 y=1150；探针大字区间按字高另传（如 700）。
- 预览网格 `grid.py` / `_sheets.py` 缩略图已改 540×960 竖版。

### 4.2 仍为横版布局，正式期在 story 内重排或自绘（无干净底板前不盲改）

- `header(c, t, t0, en, zh, num)`：内部编号位 `lerp(500, 126, e)`、英文 y=98、中文 y=150 是横版顶部位置；竖版 B 板标题在板内自绘（标题 y220 起、条目 y360 起），不依赖其默认 y。
- `spoiler` 六招卡：全局常量 `SPX, SPY, SPW, SPH = 1160, 132, 690, 560` 是横版右侧卡；竖版若用，改居中 `cx=540`、宽 ≤880、高按条目数纵向排（条目间距 64）。
- `tyd_outro.py` 结尾卡整套横版：`W,H=1920,1080`；渐变 / 大字 / 红条 / 英文 / cta 中心 960，y=470 / 579 / 645 / 950；iris 半径 1560。竖版落点：中心 x=540、视觉中心 y≈960，大字 y≈860 / 150 号，红条宽 ≤880 居中，英文 y≈1000，cta y≈1150；`_paper()` 跟随 W/H。探针期用空 `_NoOpOutro` 占位，正式期先出干净底板再渲染验收。
- 所有 `x=1450 / 1600 / 1860` 一类横版右侧坐标，竖版不可用；竖版元素水平中心 `W/2=540`，左右边距 ≥100，元素宽 ≤880。

## 5. 验收闸（final 前逐项过）

- `build` 无报错、锚点全命中；身后字区间遮罩已生成；卡片不压脸（人脸中心 ±300×±260 内无前景元素）。
- 成片 1080×1920、帧率=原片、帧数=dur×fps；真峰 ≤−1.0 dBFS、响度差 ≤1 dB；没调色、没推拉、没缩放人物。
- 字幕与录音一致、错字已纠正、无方块字；英文标签只用 ASCII；片内不出现域名 / 二维码 / 电话 / 微信 / "看主页"话术。
