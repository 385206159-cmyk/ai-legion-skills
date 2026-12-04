# doubao-cli 官方通道备忘

## 包名区分（别装错）

- 官方 scoped 包：`@bytedance/doubao-cli`，bin 名 `doubao`，入口 `scripts/run.cjs`。
- 第三方同名包：`doubao-cli`（Fullstop000 等，GitHub 逆向），与官方无关。安装/引用前核对包名。
- 隔离局部安装（不进全局、不覆盖现有自研兜底链）：
  ```powershell
  npm install '@bytedance/doubao-cli@latest' --registry=https://registry.npmjs.org/ --no-audit --no-fund
  ```
  全局安装会与现有自研 `doubao-cli` 的同名 shim 冲突，默认走隔离局部安装。

## 常用命令

| 命令 | 作用 | 是否需登录 |
| --- | --- | --- |
| `doubao --version` | 看原生程序版本 | 否 |
| `doubao --help` | 命令帮助 | 否 |
| `doubao login [--qr=small\|full\|png]` | 扫码登录；`--qr=png` 输出临时二维码图片路径 | 否 |
| `doubao auth status --verify` | 核验保存会话；未登录 rc=4 | 否 |
| `doubao logout` | 退出登录并停掉当前账号任务 | - |
| `doubao -p "<提示词>"` | 单次任务，输出后退出 | 是 |
| `doubao model list` | 列当前账号可用模型、模型 ID、推理强度 | 是 |
| `doubao --list` / `--resume <id>` / `--export <id>` | 会话列表 / 恢复 / 导出历史 | 是 |
| `doubao acp serve [--model <模型>]` | 起 ACP 服务 | 是 |

## 凭据与缓存目录（Windows）

- 登录凭据：`%LOCALAPPDATA%\doubao_cli\doubao-cli-pc-login\`（`account` / `device` / `generation`）。
  - `account` 内 `user_id` 为空即未登录；`generation.state=revoked` 表示上一张码被吊销。
- 原生程序：`%LOCALAPPDATA%\doubao_cli\app\current\doubao.exe`。
- 崩溃监控常驻：`%LOCALAPPDATA%\doubao_cli\crash-monitor\`，其 `--type=cr...` 子进程不是 login 残留，不要误杀。
- CLI 凭据与桌面端 `F:\Doubao\app\Doubao.exe` 不共享，不能自动带登录态。
- 账号隔离：CLI 扫码登录账号（UID 297322926580476）与桌面豆包 app 当前登录账号可以不是同一个；两边目录（CLI 在 `%LOCALAPPDATA%\doubao_cli\`，桌面在 `%LOCALAPPDATA%\Doubao\User Data`）、凭据、进程各自独立。CLI 调用不依赖桌面 app 是否在线，也不读取桌面账号额度。
- 非交互登录位：仅扫码；无 token/cookie/env 登录位。

## 登录机制与限制

- 登录**只支持扫码**；未发现 token / cookie / 环境变量等非交互登录位。
- 二维码授权会话由服务端短 TTL 控制，闭源无法延长；过期后 login 进程退出，需重新拉起换新码。
- 扫码成功后由 CLI 自身落凭据；用 `auth status --verify` rc=0 判定成功。
- 工具本身免费安装、不另收 License；消耗走账号额度。普通对话/联网搜索有免费档每日次数；专家模式、生图、视频超额需专业版订阅。模型只取免费档，不切付费。

## 已知坑（Windows）

- 不要在 Python subprocess 里套 PowerShell 文本解码：中文控制台 GBK 字节按 utf-8 解码会抛 UnicodeDecodeError。子进程 stdout/stderr 直接重定向到文件，Python 读文件用 `errors="replace"`。
- 判活优先 `Popen.poll()`；杀进程用 `taskkill /PID <pid> /T /F` 整树清理，避免原生子进程游离堆积。
- 子进程必须 `CREATE_NO_WINDOW | DETACHED_PROCESS`，不弹终端窗口。
- 落 `.ps1` 含中文/引号易被 ANSI 破坏；写文件优先用 Python 或 Write 工具。

## 豆包接入路线对照（调研结论摘要）

1. cookie 直连内部 SSE 纯 HTTP（doubao2api、doubao-free-api 等）。
2. Playwright/CDP 浏览器自动化（最稳但重）。
3. 官方 CLI / 桌面端桥（本技能路线；非官方路线里相对最稳）。
4. 火山方舟 Ark 官方 API —— 已明确放弃，不直连。

风控要点：2026-10-19 后不要再加 `X-Bogus` / `a_bogus` 旧签名，加了反判机器人；IP 风控码 `710022002/4` 冷却约 30 分钟、换网络或手动过滑块；纯对话受影响小，视频/生图免费额度受限。

## 本机实测记录（2026-12-04，Windows）

- 登录：`auth status --verify` rc=0，返回「登录成功，账号已通过验证」，用户 ID 297322926580476，设备 ID 1052649763144012。
- 模型清单：`model list` 可读，含 Auto(default)、seed-lite-7b（豆包 2.1 Lite）、DeepSeek V4.1 Flash、GLM 5.4、Qwen 4 Max、Kimi K3.1 Pro/高速、GLM 5.3 Flash、Qwen 3.8 Flash、Step 5、MiMo V2.6 等；各档 efforts 不同。
- 对话收口首轮（当日早）：`-p` 短问两次未拿到正文——首次 30.4s rc=3 `service_unavailable: 连接共享服务超时`；第二次挂起超 2 分钟被手动停止。判断为服务端共享通道繁忙/资源拉取问题。
- 复测轮（同日晚）三轮：
  1. 成功：`-p "用一句话回复：在的"`，12 秒内返回正文「在的。有什么要处理的，直接说。」，stderr 仅 session 帧 `session_id 38457113147585026`，进程正常退出。
  2. 本地传参瑕疵（非服务端）：`Start-Process -ArgumentList` 数组传含空格/开头带数字的 prompt「把 12 乘以 7 算出来，只给数字」，0.9s 退出、out 空，err `invalid_arguments: 无法识别参数 12`；prompt 被拆成独立 argv。
  3. 服务端偶发挂起：`&` 直调 `-p '十二乘以七等于多少，只回数字'`，挂起超 2 分钟无输出，手动 TaskStop；核查无残留 node 进程。
- 传参稳妥形式：优先 `& node run.cjs -p '单引号整段提示词'` 直调；后台化时用单字符串 ArgumentList 并对含空格参数加显式引号，或走 stdin `-p -` 管道；不要用数组形式拼含空格/数字的 prompt。
- 结论：登录态与模型清单链路通过，CLI 可出正文；但免费档收口不稳（成功 1 / 传参瑕疵 1 / 挂起 1）。接备用后端前需：单参数安全传参、超时+整树强杀兜底、多轮压测成功率与时长；复测通过前不改 `backends/`。

## 与军团后端的边界

- 本技能只负责：安装、登录验活、扫码台、免费档可用性实测。
- 是否把官方 CLI 接成军团备用后端位，属后续单独动作；验活通过前不改 `backends/`、不注册执行器总线。
- 现有 cookie 逆向兜底链（`backends/doubao.py`）保持原样，官方 CLI 只作更稳的备用候选。

## 适配器落地状态（2026-12-04）

- 已新增军团后端模块 `backends/doubao_cli.py`：同构 `available/label/ask/ask_plan/ask_review` 契约；提示词走 stdin `-p -`，输出 `--output-format json`，正文取 `result.content`，失败看 `is_error/subtype`；超时 `taskkill /PID /T /F` 整树强杀。
- 验证：`py_compile` rc=0；探针真实 `ask` 一轮 ok=true，6.2–8.5s 返回正文，session_id 可取。
- 压测：stdin+json 口径 5/5 成功，均值 5.6s、最大 8.9s（样本仍小，长期成功率/额度边界待压测）。
- 落地时点状态：模块先就绪、尚未进总线；后续接线见下一节「总线接线状态」。

## 总线接线状态（2026-12-04 后补）

- 已注册：`DoubaoCliExecutor`（id=`doubao_cli`，caps=plan/review/text/html，priority=4）包装 `backends/doubao_cli.py`；注册表 `_cls` 与 `_REGISTRY_MANIFEST` 已登记。
- 路由顺位：plan/review/worker/rework 的 prefer 链 `doubao_cli` 在 `doubao`（cookie 链）之前；官方 CLI 为主位，cookie 链降级兜底，不替换现有链。
- 会话自动清理：适配器 ask 收口后执行 `delete <session_id> --yes`；环境变量 `LEGION_DOUBAO_CLI_AUTOCLEAN`（默认 1=开）可关；删除失败静默，不影响正文结果。
- 验证：编译 rc=0；注册表健康盘点两执行器均 ok；端到端 plan 工单 ok=true；resolve 顺位 doubao_cli→doubao→其余。
- worker/rework 接线见末节「长产物链尾兜底」。

## 替代位复合兜底与长产物复测（2026-12-04 再补）

- 规划/二审替代位：`run.py` 在 `LEGION_PLANNER_PROVIDER=doubao` / `LEGION_REVIEW2_PROVIDER=doubao` 分支，把 substitute 包成 `_doubao_plan_fallback` / `_doubao_review_fallback`：先调 CLI 链 `doubao_cli.ask_plan/ask_review`，成功且非空即返回；空/失败再落 cookie 链 `doubao.ask_plan/ask_review`。复合函数签名 `(prompt, timeout, effort)`，兼容 `codex._fallback` 用 `inspect.signature` 探测 effort 关键字的调用约定。
- 降级顺位现状（付费网关总开关默认关）：
  - plan：codex 主位 → substitute(CLI→cookie) → muse；总线 resolve：doubao_cli→doubao→codebuddy→付费网关。
  - review：codex 主位 → substitute(CLI→cookie)；总线 resolve：doubao_cli→doubao→muse→…→codebuddy。
  - worker：muse→codebuddy→workbuddy(8003 超时)→doubao_cli→doubao；rework：muse→workbuddy→codebuddy→doubao_cli→doubao；豆包两级只接单文件 HTML，project 多文件包 / article_spec JSON 包不接（按 capability 自动排除）。
- 离线 HTML 复测（单文件落地页样例）：cookie doubao 2078 可见字 / 57.3s / `</html>` 闭合；doubao_cli 2291–3351 字 / 70.1–118.9s / 闭合无截断。worker 工单 `timeout=300`，两条链耗时均在预算内。浏览器渲染质量门 + 机检尚未在真实闭环验过一单，仍是遗留验证项。
- CodeBuddy 通道顺位：默认 SDK 主位（工单未指定 `channel` 走 `ask_sdk`），SDK 失败回落 ACP，ACP 再失败回落 headless `ask`；工单 `meta.channel` 可显式覆盖。额度耗尽时三通道逐级回落，最终 `ok=False`；429/限流/quota 错误记 `_quota_mark` 冷却 1 小时，health 直接跳过；Registry 按候选顺序降级，不在主位卡死。

## 长产物链尾兜底接线（2026-12-04 三补）

- 改动：`DoubaoExecutor` / `DoubaoCliExecutor` 的 capabilities 补 `html`；run() 复用 `_html_from` 提取完整 HTML，长度 <500 判 fail，落盘 artifact kind=html，口径与 Muse/CodeBuddy 一致。
- 路由：worker / rework 的 prefer 链尾追加 `doubao_cli` → `doubao`；project 多文件包、article_spec JSON 包不给豆包（Registry 按 capability 过滤，自动跳过）。
- 验证：py_compile rc=0；全量编译 312 文件 bad=0；探针 resolve 顺位 html=主链→doubao_cli→doubao，project/article_spec 候选不含豆包；mock 后端 dry 跑：含 HTML 单 ok 落 html 产物，纯文本判 fail「完整 HTML（0 字）」。
- 边界：豆包 html 仅链尾兜底，主链仍是 Muse；真实闭环浏览器质量门/机检未验；常驻守护仍是启动时旧代码，新改动需新子进程或重启加载。

## 账号对照与顺位对调（2026-12-04 四补）

- 账号对照：cookie 逆向链 `doubao` = accountId `631540850623216`（昵称「李宜晋」，旧账号）；官方 CLI `doubao_cli` = user_id `297322926580476`，设备 `1052649763144012`（刚扫码账号）。两套凭据体系独立。
- 硬约束：CLI 凭据本地加密，不导出 cookie/token；逆向链无法套用 CLI 登录态。要让 cookie 链也走新账号，只能在新账号浏览器/桌面端重新手工抓 cookie 覆盖 `doubao_cookie.txt`。
- 决策（用户选定）：CLI 主位、cookie 兜底。复合 fallback（plan/review）先 CLI、空/失败再落 cookie；四条总线 prefer 链 `doubao_cli` 均提到 `doubao` 之前。
- 验证：py_compile rc=0；全量编译 312 bad=0；探针断言四条链 `doubao_cli` 索引均小于 `doubao`。
- 遗留：CLI 账号昵称官方 CLI 不返回；兜底命中旧账号 cookie 的情况仍存在；常驻实例旧内存代码未加载本轮改动。
- 档位核对（2026-12-04）：CLI 链模型默认 Auto（`LEGION_DOUBAO_CLI_MODEL` 留空→账号自选档），思考档默认 high；cookie 链运行时探测账号内强模型、探测不到回落自动，思考档默认 high；两链 plan/review 推理档均默认 high。cookie 选强是长 PLAN 防超时保护，非写死模型；强制 cookie 纯 Auto 需改 `pick_model()`，有超时回归风险。
