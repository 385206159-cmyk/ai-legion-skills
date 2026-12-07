---
name: zm-film-produce
description: 用本机已装的「逐梦」AI 剪辑三件套（zm / zm-promo-freedom / zm-talk-visual，v1.3.1）真出一条 1080p 成片，并把同一套流程复用到新题材。用户说「出一支宣传片」「用 zm 剪」「按卡点出片」「口播配画」时使用。本 skill 只写编排纪律与 Windows 侧补丁，不复制上游代码；上游代码的许可禁止再分发，这条红线写在正文第一节。
---

# zm-film-produce：用逐梦三件套出片

一句话：**上游三件套管"怎么剪"，本 skill 管"在 Windows 上怎么把它跑通、跑对、跑完还能复现"。**

上游是作者的作品，许可允许自用与给客户商用，但**禁止转载、再分发、打包进其他产品/课程、出售、公开发布修改版、用于训练 AI**。所以本 skill 只有编排层：路径、顺序、坑、验收口径。任何"把 zm 的源码抄一份进来"的做法都越界。

## 0. 装在哪（本机事实，已验）

| 件 | 路径 | 用途 |
|---|---|---|
| 入口 | `C:\Users\李宜晋\.agents\skills\zm` | 分诊：口播→talk-visual，宣传片→promo-freedom |
| 宣传片 | `C:\Users\李宜晋\.agents\skills\zm-promo-freedom` | 七步流程、`tools/` 19 个脚本、零件库 12 类 238 件 |
| 口播 | `C:\Users\李宜晋\.agents\skills\zm-talk-visual` | 听写（sherpa-onnx）、口播配画 |
| 渲染工作区 | `C:\Users\李宜晋\zm-work\zm-promo-freedom\remotion` | node_modules 185 包 + chrome-headless-shell |
| 成片工程根 | `C:\Users\李宜晋\zm-work\zm-promo-freedom\films\<slug>\video` | 一片一目录 |
| 浏览器 | `...\remotion\node_modules\.remotion\chrome-headless-shell\win64\chrome-headless-shell-win64\chrome-headless-shell.exe` | 渲染前必须设 `$env:REMOTION_BROWSER_EXECUTABLE` |

上游源码备份（只读参考，不参与运行）：`F:\cc\products\ai-legion-skills\vendor\zmcutskill\zmcutskill-main\`。

开工前先读上游 `SKILL.md`（本 skill 不复刻它的语法）：`C:\Users\李宜晋\.agents\skills\zm-promo-freedom\SKILL.md`。它的 references 目录是关键：
`workflow-and-review.md`、`motion-and-camera.md`、`music-and-beats.md`、`story-and-copy.md`、`visual-and-parts.md`、`capture-and-build.md`、`core-principles.md`、`parts-own/INDEX.md`。

## 1. 开工前四件事（漏一件就返工）

1. **跑 doctor**：`python tools\doctor.py`，宣传片分支必须全绿。缺 `opencv` 只影响自建镜头/复刻，不影响用零件。
2. **协作模式问一句**：全自动做完交片 / 关键三步先确认。默认全自动，但要在开工时说明。
3. **交付平台定死**：抖音业务号是 9:16 竖版，宣传片默认 16:9 横版——两者不是同一支片，横版发抖音要另出竖版，别混。
4. **音乐来源确定**：见第 5 节红线。

## 2. 建工程（Windows 手动版，**不要**用 setup.py / workdir.sh）

上游 `setup.py`、`workdir.sh` 依赖 bash，Windows 直接调报 `WinError 2`；`new_video.py` 默认把工程建在 skill 目录里（会把 skill 弄脏）。所以按下面走：

```powershell
# 1) 在 skill 内建（只为拿模板与素材）
cd C:\Users\李宜晋\.agents\skills\zm-promo-freedom
python tools\new_video.py <slug>

# 2) 整包搬到工作区
robocopy ".\films\<slug>" "C:\Users\李宜晋\zm-work\zm-promo-freedom\films\<slug>" /E /NFL /NDL /NJH /NJS

# 3) 用 junction 复用已装依赖（Windows 建符号链接要管理员，junction 不要）
cmd /c mklink /J "C:\Users\李宜晋\zm-work\zm-promo-freedom\films\<slug>\video\node_modules" "C:\Users\李宜晋\zm-work\zm-promo-freedom\remotion\node_modules"

# 4) 删掉 skill 内的残留，保持 skill 干净
Remove-Item ".\films\<slug>" -Recurse -Force
```

搬过去顺手就有 `public/library/`：10 款 SIL OFL 中文字体、hz/work/facade/city 真实照片、品牌图标、`textures/live/dash_*.png`。

## 3. 写镜头（三条硬纪律）

1. **不要用 `<Sequence>` 包每一幕**。`Sequence` 内 `useCurrentFrame()` 返回局部帧，所有按全局拍号写的 `at` 全部错位。用自写条件渲染组件，子组件统一收全局帧：

```tsx
const Scene: React.FC<{from: number; to: number; f: number; children: React.ReactNode}> = ({from, to, f, children}) =>
  f < from || f >= to ? null : <>{children}</>;
```

2. **时间基准单独一个 `timing.ts`**：`FPS`、`BPM`、`FRAMES_PER_BEAT = FPS*60/BPM`、`DURATION`、`onF(beat)`。全片只从这里取时间，禁止散落写死帧号。
3. **字体**：`smiley-sans` 渲染数字 `01` 会变成 `0ll` 的形状，序号/编号一律换 `Arial, sans-serif` 600 字重；正文用思源宋体变量字重。

改完必跑：`npx tsc --noEmit -p tsconfig.json`，exit=0 才继续。

## 4. 先出静帧，再出整片

不要一上来渲 900 帧。先渲关键静帧肉眼过，改完再整片：

```powershell
$env:REMOTION_BROWSER_EXECUTABLE='<上面的 chrome-headless-shell.exe>'
npx remotion still src/index.ts <CompId> "..\out\f0420.png" --frame=420 --log=error
```

静帧要覆盖：片头、每个转场前后、每个数字定住、落版。**每次改完视觉都要重渲对应帧确认，不能凭想象。**

### 一条命令渲完整片（推荐，已实测）

```powershell
powershell -NoProfile -File "<skill>\scripts\render.ps1" `
  -FilmDir "C:\Users\李宜晋\zm-work\zm-promo-freedom\films\<slug>\video" `
  -Composition "<CompId>" `
  -Out "...\films\<slug>\out\成片.mp4" `
  -Audio "...\films\<slug>\out\mix2.wav"   # 可省；给了就自动换轨 + loudnorm
```

它干三件事：设 `REMOTION_BROWSER_EXECUTABLE`（用 `$env:USERPROFILE` 拼，脚本内**不许写中文路径字面量**，PS 5.1 会按 ANSI 读成乱码导致 Test-Path 假阴性）→ `npx remotion render src/index.ts <CompId> <out>` → 可选 `ffmpeg -c:v copy -map 0:v -map 1:a -af loudnorm` 换音轨（画面不重渲）。加 `-Frames "860-889"` 可先渲小段试。


## 5. 声音（许可红线）

上游 `SKILL.md` 明确：**本项目不带任何音乐、绝不私自下载无授权歌曲。**

- 用户提供有授权曲目 → 走上游 `tools/zm_music.py` / `cut_song.py` / `zm_hits.py`。
- 用户没给 → **自产**，两条都已在 `scripts/` 里：
  - `gen_bed.py`：numpy 纯合成节奏床（给定 BPM/时长/段落层次），零版权风险。出 `bed.wav` 后跑 `ffmpeg -af loudnorm=I=-14:TP=-1.5:LRA=11` 得 `bed_norm.wav`。
  - `zm_sfx_synth.py`（上游自带）：`whoosh / sub / riser / shimmer / click / ticks / buzz` 七种，够转场与落点用。
  - `mix_sfx.py`：按拍点表把音效铺到床上，**同时输出 `mix.wav`（全轨）和 `sfx.wav`（只有音效）**。后者是量片工具的 `--nobgm`，没有它测不出同步点。
- 自产床的拍点是数学确定的，`hitF` 直接等于 `onF`，不必跑 `zm_hits.py`。

**同步点必须做三件事，缺一件量片就判"音效不够重"**（实测：不做 7/7 全挂，做了降到 2/7）：

1. **对齐切点帧，不要对齐"感觉"**。音效时间写成 `帧号/30 - 1/30`（提前一帧起手）。实测把 2.90s 改成 `90/30 - 1/30 = 2.967s` 后，"画面 ±2 帧内有硬的一下"才成立。差 0.1 秒就出窗口。
2. **音效加厚**：同步点上的音效增益给到 1.2–1.3（普通点缀 0.5–0.6）。
3. **让音乐让开**：同步点 ±0.32s 对床做 −5.5dB duck，余弦包络起落 0.1s。BGM 一直是满的，音效再重也高不过 6dB。

做完这三件，整体峰值会冲过 0.89，别用整体缩放硬压（会把 BGM 压没），改成渲完后 `ffmpeg -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11` 补回来，画面不用重渲。

## 6. 量片（交片前必跑，不许跳）

```powershell
cd C:\Users\李宜晋\.agents\skills\zm-promo-freedom
python tools\zm_film_check.py --film "<成片>" --nobgm "<纯音效 wav>" --beats "<beats.json>" --mood 燃|中|松 `
  --cuts 90,240,330,480,660,840 --cues "<cues.json>" --out "reviews\量片报告.md"
```

- `beats.json` 最小可写 `{"t0":0.0,"T":0.5}`（120BPM）；有 `downbeats` 更准。
- `--nobgm` 必须是**纯音效**版，不是静音版；静音版会让"音效比音乐高 dB"全为 0，同步点必然判不过。
- `--mood` 按片子真实调性选：快剪商业片选「燃」，克制商务片选「中」。用「燃」去量一支慢片，永远不过，那不是片子的错，是档位选错。
- 十项里**第 5 项（主体占画面中位 ≥45%）对极简深底大字片天然不友好**——这类片子主要靠留白，量出来 15% 左右是常态。要么承认这是风格选择并写进交付说明，要么把主体真放大/加满屏内容层，不能嘴上说"过了"。

## 7. 两道关口与独立终检（上游纪律，照做）

- 关口一 `tools\zm_check.py plan`：先写 `spec.md`（题材/受众/时长/节奏/禁止项）+ profile/styleframe/fit/phase，过了才写正式镜头代码。
  **本机已犯过一次错**：先写代码后补关口。流程倒置要在交付说明里如实写，不要假装按顺序做的。
- 关口二 `tools\zm_check.py deliver`：要 video/review/notdone/filmcheck/project/draftcheck 齐。
- 独立终检：每轮派**全新无上下文**的审片人，先写"第一眼"，再按画面八条 + 转场/卡点/运镜/丝滑四项逐条判。

## 8. 复用一支已跑通的工程（最快路径）

`films\youxin_ai_site` 是已验的活样板（30s / 1920×1080 / 30fps / 900 帧 / 七幕 / 真实官网截图 / 自产音床+16 处音效）。

换题材时只改三样：`src/film/timing.ts` 的 `DURATION`、`src/film/*.tsx` 的文案与段落、`public/live/` 里的真实素材。渲染依赖不用重装，`mklink /J` 指过去即可。

真实素材抓取（比找图强）：官网用 `curl` 拿 HTML → `chrome-headless-shell --headless --screenshot= --window-size=1920,1400 --hide-scrollbars --force-device-scale-factor=1` 出 1:1 截图。片里引用的数字必须是页面原文，并标"数据来源·官网实时统计"，不许编客户业绩。

## 9. 交付口径

交片时一起给：成片 mp4、关键静帧、`量片报告.md`、`cues.json`、复现命令。**不过的项要列出来并写原因**（风格取舍 / 未做 / 待补），不许整段略过。

## 10. 本机已知坑（按踩过的次数排）

| 坑 | 现象 | 正解 |
|---|---|---|
| PowerShell heredoc | `python - <<'PY'` 报 `Missing file specification after redirection operator` | 改成写 `.py` 文件再 `python x.py` |
| PowerShell 引号 | `.Replace("...\"中文\"...")` 报 `Missing ')' in method call` | 用 Python 脚本做替换，别在 PS 里拼引号 |
| `new_video.py` | 工程建在 skill 目录里 | 搬出 + 删残留 |
| `setup.py`/`workdir.sh` | `WinError 2` | 不用它，手动 robocopy + junction |
| `Sequence` 局部帧 | 所有 `at` 错位 | 自写 `Scene` 条件渲染 |
| 量片缺 `--nobgm` | 同步点永远是 0 个 | 出 `sfx.wav` 纯音效版 |
| 光扫用 `100deg` 渐变 | 画面出现斜的硬边 | 用 `90deg` + `skewX()` 倾斜 |
| 数字序号用 smiley-sans | `01` 看成 `0ll` | 换 `Arial, sans-serif` |
| 逐张出现的能力卡 | flex 动态居中导致构图左右跳 | 三张常驻、未点亮降透明度 |
| 镜头横移过大 | 第三张卡被切出画面 | 横移 ≤±80px，卡总宽留 200px 余量 |
