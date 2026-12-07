---
name: brand-film-motion
description: 用代码（HTML + GSAP 时间轴）做 15 秒品牌片/能力展示片：动效密度有硬门槛（≥90 tween/8 mechanic/8 camera move），产品必须在画面里真的在工作。适合企业获客宣传片、工具演示片、招商/背书片。与 hyperframes-video 共用渲染引擎，与 promo-film（电影感镜头）互补。
---

# brand-film-motion：代码驱动的 15 秒品牌片

一句话：**片子不好看不是模型差，是动效太少、产品没在画面里工作。**

上游：栗噔噔开源的 `code-brand-film`（github.com/nutllwhy/code-brand-film，原版 1920×1080、含三道审计脚本与本机渲染指令；许可证见该仓库 LICENSE / THIRD_PARTY_NOTICES）。本 skill 是军团把这套机制落成 9:16 可执行版的固化，不重抄上游正文。

## 什么时候用 / 不用

- 用：15 秒企业品牌片、能力展示片、工具演示片、服务商背书片；要"每一帧都在动"而不是"图配字"。
- 不用：真人/数字人口播（走 `h3-digital-human`）；电影感实拍宣传片（走 `promo-film`）；只需要静态图文（走 `hyperframes-video` 基础版式）。

## 开工前置（顺序别反）

1. **先修渲染**：`$env:HYPERFRAMES_BROWSER_PATH = "C:\Program Files\Google\Chrome\Application\chrome.exe"`。不设就一定会卡在 `Checking browser`（根因：CLI 去拉 chrome-headless-shell，代理下恒 0 字节死等）。详见 `hyperframes-video/SKILL.md` 同名小节。
2. **先定一句话钩子**：必须是"客户的代价"，不是自我介绍；带物理动词的隐喻句（把印章砸下去 / 穿过 logo 的孔）才有画面，抽象隐喻（墨滴涟漪粒子光）直接退回重写。
3. **再定时间表**：五幕落同一 beat 网格，切点不许各切各的。

| 幕 | 时间 | 任务 |
|---|---|---|
| Hook | 0–3.0s | 一句代价，画面里就要有东西在动 |
| Development | 3.0–6.0s | 产品开始工作（界面/流程/真实数据） |
| Turn | 6.0–9.5s | 反转：原来看不见的代价被摊开 |
| Payoff | 9.5–12.5s | 结果交付，数字落地 |
| Landing | 12.5–15s | 品牌 lockup + 一句 CTA |

## 硬门槛（少了就不叫这个片型）

- ≥90 个非填充 tween；≥8 种 mechanic；≥2 个非 crossfade 转场；≥8 种 ease；≥8 个 camera move；每个 act ≥5 个定时事件。
- 至少两幕必须"产品在工作"：界面在打字、节点在亮、报表在浮出、后台在跑。纯抽象画面一律拒。
- 动效挂在 `.cam` 相机层，**不许直接缩放元素**（直接 scale 元素会糊、会抖）；全片只允许一次 pull-back。
- 中文字必须嵌 subset woff2（Noto Serif SC / Sans SC）；系统 CJK 在无头浏览器里会静默换字体，导致整段版式位移。
- 文案要有出处文件（copy.md），素材要有出处（assets.md）；logo 不许重画，不许用聚合站图凑。

## 色板（两套，别自创第三套）

- 暗：`#10142A` 底 + `#F3EDE2` 字 + `#F5B860` 高光。
- 亮：`#F4F2ED` 底 + `#15171C` 字 + `#2B5CFF` 强调。**accent 只能做高光，不许铺成底色**。
- 浅底比黑底更抗"AI 味"：纯黑底大字卡是本军团已被否的形态，做 15s 品牌片默认走亮色板。

## 9:16 竖版怎么落（军团实测口径）

上游只有 1920×1080。要出竖版，两条路：

1. **快路（已跑通，30 分钟级）**：`hyperframes-video` 的 9:16 工程 + 浅色主题替换 + 满幅人像 + 逐句配音落点。实测 1080×1920 / 450 帧 / 15.0s，渲 39s。**动效密度仍比上游低一个数量级**，只适合要快、要稳的单子。
2. **正路（要"惊人"就得走这条）**：改 `hyperframes.json` 画布到 1080×1920，把上游 `.cam` 相机层与密集 tween 全部重摆到竖幅安全区（top 8% / bottom 12% 不压字），重跑三道闸门。相机 move 在竖版要减横向、加纵向推近。

## 三道闸门（不过不算交付）

| 闸门 | 查什么 | 通过标准 |
|---|---|---|
| `scripts/film_audit.py` | 代码层：tween 数、mechanic 种类、ease 种类、camera move、act 内定时事件 | 打印 `0 failed` |
| `scripts/layout_audit.mjs` | 浏览器层：元素出界、压字、安全区 | 打印 `0 failed`（需 puppeteer-core） |
| `scripts/frame_audit.py` | 渲染后像素：黑帧、静帧、闪烁 | 打印 `0 failed` |

闸门不过不许说"做完了"；`rc=0` 不等于过了闸门，要看 `0 failed` 字样。

## 声音

- 一句台词一次合成，不按词切；整条 pitch 跨度压在 2Hz 内（切碎了会"发抖"，已被用户一耳否过）。
- 逐句按场景 start 落点（adelay），成片整轨 `loudnorm` 到 −16 LUFS / TP −1.5；交付前 `ebur128` 量一次，低于 −18 就重编音频（`-c:v copy`）。
- 配乐走 Python 合成或现有素材，按五幕给不同情绪层，不做一条平铺。

## 交付

```text
产出：<mp4> + <工程目录> + <三道闸门输出>
验证：ffprobe 摘要 + ebur128 −16LUFS + 抽帧联系表
限制：动效密度实测数（tween/mechanic/camera move 各几条）、未过的闸门
下一步：唯一建议
```
