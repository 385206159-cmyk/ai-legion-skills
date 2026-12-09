# no-shoot-30s · 无实拍六段骨架

一条 30 秒竖版（1080×1920 / 30fps）的成片模板：**不拍人、不备素材、不配音**，靠卡片排版 + 一段自有站的真实页面"窗口内滚动"撑住。

配套说明：`docs/23-无实拍六段骨架配方.md`。

## 六段（各 5 秒）

| 段 | 内容 | 数据来自 |
|---|---|---|
| 01 | 客户第一句问"多少钱" | 开场钩子，无素材 |
| 02 | 三行价目 | 价格单一真源（6800 起 / 1.28 万 / 3000 起，勿改口径） |
| 03 | 自有站真实截图，窗口内匀速滚动 | `assets/site/shop.jpg`（用 `scripts/cap_site.js` 现抓） |
| 04 | 模板站 vs 自己写，两列对比 | 无素材 |
| 05 | 工期 7–12 个工作日 | 无素材 |
| 06 | 域名收尾 | 只用完整域名 |

## 跑起来

```powershell
# 1) 字体：Windows 自带黑体拷一份进工程（仓库不存字体，避免版权与体积）
Copy-Item 'C:\Windows\Fonts\simhei.ttf' 'assets\fonts\HFSC.ttf'

# 2) 抓自有站整页图（需本机 Chrome 的 CDP 端口；改脚本里的 URL 与输出目录）
node scripts\cap_site.js

# 3) 校验 + 出片
$env:HYPERFRAMES_BROWSER_PATH='C:\Program Files\Google\Chrome\Application\chrome.exe'
node <hyperframes>/bin/hyperframes.mjs check .
node <hyperframes>/bin/hyperframes.mjs render . -o renders\demo.mp4 -q draft -w 1 --fps 30
```

30 秒竖版 draft 约 1.5 分钟出片。

## 改的地方只有三处

1. 六段文案：`<section id="s1..s6">` 里的文字 + `subs[]` 数组（底部字幕按 5 秒切段）。
2. 第 3 段截图：换 `assets/site/shop.jpg`，再调 `tl.fromTo('#shot1', … y: -1010 …)` 的滚动距离。
3. 价目：只从价格单一真源取，禁自己编价；禁词见业务口径。

## 已知坑

- 脚本里出现 `performance.now()` → lint 判 `non_deterministic_code`（error）。字幕跟时间用 `gsap.ticker` 读 `tl.time()`。
- 字体必须放工程内相对路径 + `@font-face`，`file:///C:/Windows/Fonts` 会被 Chrome 拒绝。
- 竖版用 `justify-content:center` 会偏上、下半屏空；用 `flex-start + padding-top:400px`。
- 窗口截图下方压一行字时，先量窗口实际底边（本次 540px，配合 `margin-top:30px` 才不压字）。
