---
name: doubao-cli-official
description: 安装并验活字节官方 @bytedance/doubao-cli（终端/自动化工作流豆包通道），起本地常驻扫码台自动换码完成登录，核验免费档对话与可用模型。当需要在本机装官方豆包 CLI、跑扫码登录、做本地扫码网页、评估官方 CLI 作为豆包备用后端，或排查 doubao-cli 登录态/凭据/命令时使用。不含军团后端接入，不切付费档。
---

# doubao-cli-official

把官方豆包 CLI 当作一条更稳的豆包备用候选通道：隔离安装 → 扫码登录 → 免费档实测。本技能不逆向私有协议，不改军团后端。

## 什么时候用

- 要在本机安装官方 `@bytedance/doubao-cli` 并确认可运行。
- 登录需要扫码，想要一个长期挂着、过期自动换新码的本地网页，而不是手动反复发二维码图片。
- 核验登录态、列出可用模型、跑一次免费档短对话。
- 排查 CLI 凭据目录、登录报错、进程残留。

## 什么时候不用

- 把 CLI 接进军团执行器总线或改写 `backends/`：属后续单独动作，验活通过前不做。
- 火山方舟 Ark 官方 API 直连：已放弃，不要走。
- 付费模型 / 专家模式 / 生图视频超额订阅：本通道只取免费档。

## 1. 隔离安装

默认局部安装到独立目录，不进全局、不覆盖现有自研 `doubao-cli` 兜底链（官方包 bin 也叫 `doubao`，全局安装会与现有同名 shim 冲突）。

```powershell
mkdir F:\tmp\doubao_cli_official; cd F:\tmp\doubao_cli_official
npm init -y
npm install '@bytedance/doubao-cli@latest' --registry=https://registry.npmjs.org/ --no-audit --no-fund
```

安装后入口：`<隔离目录>\node_modules\@bytedance\doubao-cli\scripts\run.cjs`，用本机 node 调用。先验版本：

```powershell
node <run.cjs 路径> --version
```

包名区分、命令清单、凭据目录与已知坑见 [references/cli-notes.md](references/cli-notes.md)。

## 2. 验活

未登录先确认状态：

```powershell
node <run.cjs 路径> auth status --verify   # 未登录 rc=4，输出 login_required
node <run.cjs 路径> model list              # 需登录；列可用模型与强度
node <run.cjs 路径> -p "用一句话回：在的"    # 需登录；单次短问测免费档
```

## 3. 本地常驻扫码台

后端脚本会拉起 login 子进程、把当前有效码复制到 `qr.png`、每 3 秒核验登录态；login 进程过期退出后自动重启换新码。页面每 3 秒破缓存换图并轮询状态。

先把页面模板放到状态目录（脚本启动时也可直接引用 assets 下模板）：

```powershell
# 环境变量按需覆盖；不传则用默认值
$env:DOUBAO_CLI_ISO   = "<隔离目录>"
$env:DOUBAO_CLI_ENTRY = "<run.cjs 路径>"
python <本技能>\scripts\cli_qr_live.py
```

- 网页地址：`http://127.0.0.1:<端口>/cli_scan.html`（默认端口 8951；页面模板在 `assets/cli_scan.html`）。
- 状态文件：`stage/status.json`，取值 `waiting / expired / ok / timeout`。
- 二维码图：`stage/qr.png`。
- 手机豆包 App 扫码并确认；页面变「已登录」即成功。

### 停台

```powershell
# 按台进程 PID 整树停止，避免原生子进程残留
taskkill /PID <台PID> /T /F
```

## 4. 接入评估口径

验活通过后，再决定是否接成备用后端位，评估口径：

1. 免费档普通对话能否稳定收口（时长、成功率、正文长度）。
2. `model list` 给出的免费模型与推理强度。
3. 与现有 cookie 兜底链（`backends/doubao.py`）的优先级/兜底关系。
4. 确认不触发付费开关、不切付费模型。

## 资源导航

- `scripts/cli_qr_live.py`：扫码台后端（参数化路径与端口，标准库实现，无第三方依赖）。
- `assets/cli_scan.html`：扫码台页面模板。
- `references/cli-notes.md`：命令表、包名区分、凭据目录、Windows 踩坑、风控与路线对照。
