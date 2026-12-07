---
name: codecut-studio
description: "代码可视化剪辑台（模仿阿杜导演 CodeCut 范式）：一个工程=一个文件夹（video.json 为唯一事实源），改 JSON 即改片，build → 预览抽帧 → render 出 1080×1920 mp4，可挂旁白、可在 HTTP 剪辑台按时间点下指令。用于把'文案/分镜'按代码式可控方式做成竖版短视频，替代反复手搓剪辑工程。"
---

# CodeCut · 代码可视化剪辑台

## 定位

整条片子就是 `projects/<slug>/video.json` 一个文件：段落=数组元素，时间线=start/duration 累加。
任何修改都落在 JSON 上，再 `build` 生成 HTML 时间轴，`render` 出 MP4。AI 与人都改同一份 JSON，天然可版本化、可批量、可回滚。

底层渲染引擎复用本地 `hyperframes`（脚本 JSON → HTML 时间轴 → 确定性 MP4）。

## 版本与并行

- 每次 `save`（`set` / `patch` / `new`）之前自动把当前 `video.json` 复制到 `projects\<slug>\versions\vNNN_<时间>_<原因>.json`，每工程只留最近 40 版。
- `undo` 先把当前态存一版（reason=before-undo），再恢复目标快照并重建，所以撤销本身也可撤销。
- 导出为异步任务：同工程防重入（状态文件 `renders\status.json`），跨工程最多 2 个并行；每次成功导出追加 `renders\history.json`（ts/out/size/ok）。

## 目录与事实源

```
F:\cc\vp\codecut\
├─ codecut.py            # CLI + HTTP 剪辑台服务
├─ ui\index.html         # 剪辑台单页（左场景/素材、中预览、下时间线、右 AI 工位）
├─ templates\*.json      # 模板
└─ projects\<slug>\
   ├─ video.json         # 唯一事实源（改这里）
   ├─ assets\            # build 时自动复制进来的图片
   ├─ index.html         # build 产物（勿手改）
   ├─ renders\           # 导出 mp4
   ├─ vo\                # 旁白 mp3 + vo.json（若挂配音）
```

`video.json` 结构：`{name, slug, duration, brand{name,site}, scenes:[{type,start,duration,...}]}`。
- `start`/`duration` 必须连续、末段结束=总时长（`build` 会校验）。
- `type` 常用：`hook / image / metric / quote / end / bullets / spec / chat / split`。
- `image` 段用本地绝对路径，`build` 会复制进 `assets`。

## 常用命令

```powershell
$py='F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\.venv\Scripts\python.exe'
cd 'F:\cc\vp\codecut'
& $py codecut.py ls                        # 列工程
& $py codecut.py new <slug> <template>     # 从模板建工程（自动 build）
& $py codecut.py show <slug>               # 打印时间线
& $py codecut.py set <slug> <at秒> <字段> <值>   # 按时间点改字段（自动 build）
& $py codecut.py build <slug>              # 只重建 HTML
& $py codecut.py render <slug>             # 出 mp4
& $py codecut.py serve 8787                # 起剪辑台（隐藏窗口后台跑）
& $py codecut.py versions <slug>            # 列出所有版本快照（每次改动前自动存一版）
& $py codecut.py undo <slug> [steps]        # 回退到上一版并自动重建（默认回退 1 步）
```

剪辑台地址 `http://127.0.0.1:8787/`：
- `GET  /api/projects`、`GET /api/project?p=slug`
- `GET  /api/frame?p=slug&t=秒`（单帧预览，取 scene 内的静态帧）
- `POST /api/patch {p, at, field, value}`（按时间点定位片段并改字段，自动重建）
- `POST /api/undo {p, steps}`（回退版本并重建）、`GET /api/versions?p=slug`
- `POST /api/render`（异步、同工程防重入、跨工程最多 2 个并行）、`GET /api/render_status?p=slug`、`GET /api/render_all`
- `POST /api/studio {p}`（拉起 hyperframes Studio 做细调）

服务用 `Start-Process -WindowStyle Hidden` 起，禁止弹终端窗口。

## 挂旁白（让片不哑）

1. `vo.py` 按段写英文/中文口播句，逐句 `edge-tts`（默认 `en-US-AriaNeural`，rate 可按段落时长调）。
2. 每句时长必须 ≤ 该段 slot（实测 `ffprobe` 取 duration），超了先减字或加 rate，再重跑。
3. 用 `adelay=<start毫秒>|...` + `amix=inputs=N:normalize=0` 按 start 铺轨，`-c:v copy -t <总时长>` 混流。
4. 混完必须实测：`ebur128` 看 peak ≤ -0.3 dBFS，`silencedetect` 看空隙落在段落交界（说明没串段）。

## 质量门（交付前必须过）

- `render` 后 `ffprobe`：1080×1920、30fps、时长与 `video.json` 的 duration 误差 ≤ 0.1s。
- 抽帧目检 3 个时间点（首段、含图中段、末段），检查文字不重叠、不被裁切。
- 有旁白时：音轨存在（aac）、peak ≤ -0.3 dBFS、无跨段串音。
- UI 改动后必须重启服务再截图（服务启动时缓存 HTML）。

## 已知坑

- `render.ps1` 末尾调用 `Get-FileHash` 在受限上下文会报 CommandNotFound，**不代表渲染失败**：以 `ffprobe` 实测 mp4 为准。
- `image` 段的 `image_caption` 会压在底部 caption 上产生重影，竖版默认去掉。
- 时间线不可见/被顶出视口：`.main` 需 `grid-template-rows:minmax(0,1fr)`，`.stage` 需 `overflow:hidden`。
- 改 JSON 后忘记 `build` 就 `render`，出的是旧版式。
- **中文控制台编码坑**：Windows 下 PowerShell 输出是 GBK/混排，`subprocess.run(text=True)` 默认 utf-8 解码会在读线程抛 `UnicodeDecodeError`，进程永久卡在 running。本机已改为 `run_cmd()`：输出重定向到 `renders\*.log`、不进管道。
- **warmCheck 继承管道坑**：hyperframes 会派生常驻 `warmCheck.js` 并继承 stdout，用 `PIPE` 时 `communicate()` 永远等不到 EOF → 导出假死。同上，只能落日志文件，不能接管道。
- 并发导出：两个工程同时跑时每个约 110–120s（单跑约 50s），属正常争用；上限 2，靠 `RENDER_SLOTS` 信号量控制。

## 交付口径

成片 + 封面复制到项目目录，文件名写清「主题_版本_时长」，直接发聊天窗口，不只给路径。
每次完事写 `F:\cc\products\chat_hub.db` 的 `ledger` 表并回读校验，同步更新平台运作全手册。
