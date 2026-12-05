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

## CodeBuddy 额度与积分抵扣规则（2026-12-04 核查）

- 计费单位 Credits（积分）。系统**默认先扣体验包免费额度，不足时按到期顺序自动抵扣赠送包/付费积分**（专业版、加量包等）；这是腾讯账号侧默认行为，**CLI 与军团后端都没有"开启积分抵扣"的开关，也无需配置**。
- 当账号没有任何可用 Credits 可抵扣时，账号被停用、CodeBuddy 功能不可用；代码侧无法绕过，只能在 CodeBuddy 官网个人主页开 Pro（个人版 $10/月 2000 积分）或买一次性加量包——属花钱决策，需用户授权后再做。
- 余额/用量/使用历史**CLI 无命令可查**（help 无 balance/usage/credits 子命令），只能在 CodeBuddy 官网个人主页查看。
- 自定义模型 `custom-local:*`（即本机 models.json 里 678api 那批）**不消耗 Credits**；但该 678api key 历史余额不足，不能当 CodeBuddy 耗尽后的兜底。
- 实测（2026-12-04，账号登录态正常）：`hy4flash-free` 短问 7.3s 回「在的」、短 HTML 9.2s 完整闭合、SDK 适配器 5.2s 返回 `ok:true`。**当前免费额度并未耗尽**；此前闭环里 CodeBuddy 腿 0 字不是额度问题，属长产物正文抽取/链路问题，另案排查。
- 后端加固（executors.py）：CodeBuddy 失败报错除 429/限流/quota 外，补充识别 credit/balance/insufficient/subscription/余额/积分/额度/付费/套餐到期，命中即 `_quota_mark` 冷却 1 小时，health 直接跳过，避免每个工单先撞一次耗尽态。
- 边界：CLI `--fallback-model` 仅 `--print` 生效，SDK/ACP 通道不走；备用模型档同账号扣同一池 Credits，救不了额度耗尽；不耗 Credits 的只有 custom-local（678api）。

## WorkBuddy 通道对接盘点（2026-12-04 深夜四）

- 同源判定：WorkBuddy 与 CodeBuddy 是同一套 agent 内核（`@genie/agent-cli`，publishName `@tencent-ai/codebuddy-code`，版本 2.181.0）；CLI 命令同为 `codebuddy`/`cbc`，支持 `-p/--print` headless、`--acp`、`--serve`、Python SDK（`codebuddy-agent-sdk`）。Pachat 接 agent 走的就是这类程序接口，照搬方向成立。
- 本机现状：WorkBuddy v5.12.3 桌面端在跑（`F:\软件\workbuddy\versions\5.12.3\WorkBuddy-app.exe`，多 Electron 进程）；登录态在 `~/.workbuddy`（壳内加密存 `workbuddy.db`/`keyblob`）。
- 旧军团 workbuddy 腿：`backends/workbuddy.py` 走自研 HTTP 桥 `http://127.0.0.1:8003/api/role_chat`，桥进程未起 → health 判 8003 不可达。该桥是中间层，非 WorkBuddy 原生接口。
- 桌面打包版结构：主 bundle 压在 `app.asar`；解包出 lite-wb 轻量包 `resources/app.asar.unpacked/cli/dist/codebuddy-lite-wb.mjs`（14.2MB），用本机 node `~/.workbuddy/binaries/node/versions/22.23.4-6/node.exe` 可独立起进程，`--version` 2.181.0。
- 卡点：独立 CLI 子进程读不到桌面壳登录态——短问偶发离线兜底，正式请求（HTML）报 `Authentication required. Please use /login`。壳 token 加密在 DB/keyblob，`credentials/gongyi-expert` 是另一产品 token，与 Code 登录态无关。
- CLI 可用环境变量：`CODEBUDDY_HOME`/`CODEBUDDY_CONFIG_DIR`/`CODEBUDDY_DATA_ROOT` 指定配置目录；`CODEBUDDY_AUTH_TOKEN`/`CODEBUDDY_API_KEY` 注入令牌；`CODEBUDDY_BASE_URL` 指定端点；`CODEBUDDY_CODE_PATH` 指定 CLI 二进制。
- 接通路径（按成本排序）：
  - A（推荐，对口 CodeBuddy/Pachat 模式）：用 WorkBuddy 自带 CLI 跑一次 `/login` 浏览器授权，token 落 CLI 用户目录；之后复用 CodeBuddy 三通道适配器（CLI/ACP/SDK），只换 node/js/配置目录。需用户配合完成一次登录。
  - B：从壳 DB/keyblob 提取明文 token，用 `CODEBUDDY_AUTH_TOKEN` 注入；成本高、易碎、涉敏感凭据，不优先。
  - C：桌面端起 `--serve` 本地 HTTP/ACP，军团走端口对接；需验证壳是否开放外部连接。**2026-12-04 实测排除**：WB 相关进程当前监听端口（主壳 61090/61080/51659/51658/51656/39140、18488、node 61113）根路径全 404 内部 IPC；8974（workbuddy-cua）是静态文件服务（`file not found: index.html`）；39099 文档引擎；51660 非 HTTP。壳未开放标准 agent HTTP/ACP 路由。
  - D：CDP 驱动桌面对话窗（同 Trae/Loomy），最重最稳。
- 红线：鉴权未通前，不把 workbuddy 腿接进主链，否则全 fail；当前保持旧 8003 桥关闭状态。

### 2026-12-04 深夜五：WB CLI 鉴权实测收口

- 配置目录实测矩阵（sandbox 包 `dist/codebuddy-lite-wb.mjs` 与壳解包 mjs 两条入口结果一致）：
  - 默认目录 / `CODEBUDDY_HOME=~/.codebuddy`：报 `Authentication required`。
  - `CODEBUDDY_HOME=~/.workbuddy`：短问偶发回「在的」，但一旦真实出活请求（要三句正文 / 带模型）仍报 `Authentication required`。结论：壳内加密 vault（`~/.workbuddy/security/<uuid>/data` + 根 `keyblob`）CLI 子进程解不开，**不能静默复用壳登录态**。
- 同源对照：CodeBuddy 品牌入口（sandbox 包 `bin/codebuddy`）读 `~/.codebuddy/security` 凭据可解锁，`hy4flash-free` 三句正文正常产出；WB 品牌（lite-wb）入口只认 WB 凭据条目，同一 vault 不互通。
- 官方非交互认证（docs/codebuddy.ai IAM / env-vars）：
  - `CODEBUDDY_API_KEY`：模型接口调用密钥，`-p` 非交互模式始终使用；中国版须另设 `CODEBUDDY_INTERNET_ENVIRONMENT=internal`。
  - `CODEBUDDY_AUTH_TOKEN`：WorkBuddy Code 平台认证令牌，用于所有平台接口调用。
  - API Key 获取：中国版 https://copilot.tencent.com/profile/ ；CLI 无独立 login/logout/whoami 子命令，交互登录走 TUI 内 `/login` 斜杠命令。
- 接通剩余两条合规路径：① 用户从官网拿 API Key（或平台 token）提供，env 注入免浏览器；② 拉起 CLI TUI 内 `/login`，用户浏览器完成一次 OAuth 授权落 token。路径 B（壳 DB/keyblob 提取明文 token）成本高、易碎、涉敏感凭据，不做。
