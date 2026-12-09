# Langflow POC 探针脚本（2026-12-09）

配套文档：`docs/21-开源底座选型与Langflow-POC.md`。

## 用途
本机裸跑 Langflow 1.14.0（Python 3.11 venv，`E:\langflow\.venv`），接入智谱 OpenAI 兼容端点并校验免费模型；另含全量网关探活脚本。

## 复跑顺序
1. 登录拿 token：`auth_probe.py`（探测 provider 与变量定义）。
2. 回读已存变量：`list_vars.py`。
3. 落库端点凭据：`add_zhipu.py`（写 `OPENAI_COMPATIBLE_BASE_URL` / `OPENAI_COMPATIBLE_API_KEY`）。
4. 列出端点发现的模型：`list_models.py`。
5. 带凭据校验免费模型：`validate_zhipu.py`。
6. 免费档延迟探针：`test_zhipu_free.py`；全量网关探活：`probe_all.py`。
7. 端到端最小流程：`add_openai_vars.py`（落库 `OPENAI_BASE_URL` / `OPENAI_API_KEY`）；`test_chatopenai.py`（ChatOpenAI 直连对照）；`test_zhipu_paths.py`（v4 与 `/v1` 路径对照）；`probe_baseurl.py`（base_url 拼接二分）；`list_flows.py`（列流程）。
8. 分层延迟：`latency_tiers.py`（裸 HTTP / 单节点 / 双节点串行 / N 跳接力链，结果 `latency_tiers.json`）。

## 端到端验证结论（2026-12-09）
最小流程 Simple Agent（Chat Input → Agent → Chat Output）后端 run 接口两次复跑均 HTTP 200，回包正确（1.95s / 2.54s）。直连对照：裸 httpx 打 v4 `/chat/completions` 200；ChatOpenAI(base_url=v4) invoke 0.95s 回包正常。

## 契约要点（踩坑记录）
- 变量创建接口 `POST /api/v1/variables/`，body 必须带 `default_fields: []`，否则 422；PATCH 更新 body 必须带 `id`。
- `validate-provider` 不从库回读密钥，`variables` 必须显式带 base_url 与 api_key，否则报鉴权失败（接口契约，非端点故障）。
- 每个 provider 只存一组 base_url + key；多模型名在节点上切换。
- env 兜底在 1.14 受请求级开关与必需变量白名单两道闸限制，不可靠，后端变量落库为准。

### 1.14 运行时两个卡点
1. **provider_ssrf 安全闸**：`.env` 把 provider key 注入进程 `os.environ` 后，组件取值被判定为"环境来源凭据"，禁止发往非默认端点，报 `Refusing to send a server-provisioned API credential ...`。解法：`.env` 不存端点/key（凭据只留库变量），可加 `LANGFLOW_PROVIDER_CREDENTIAL_ALLOWED_HOSTS=<host>` 白名单双保险，重启 Langflow 进程（非重启系统）。
2. **OpenAI Compatible 扩展强制补 `/v1` 后缀**：`lfx_openai_compatible` 的 `extension.json` 声明 `base_url_suffix: "/v1"`，base_url 不以 `/v1` 结尾就自动追加；与智谱自带 `/v4` 路径冲突，拼成 `/v4/v1/chat/completions` 404，且智谱无 `/v1` 别名。绕行：改用内置 **OpenAI** provider（变量 `OPENAI_API_KEY` / `OPENAI_BASE_URL`，实例化不追加后缀）。

## 敏感项（禁止入库）
- `.env`（超管密码）、`server.log`/`install.log`、`*.venv`、探针结果里的长 key 均不进仓。
- 脚本运行时从 `F:\cc\products\...\secrets.local.json` 读 key，源码不内嵌明文密钥。

## 排除项
- CodeBuddy 付费官方 API（`CODEBUDDY_OFFICIAL_API_KEY` / claude-opus-4.6）按要求不接入、不调用。

## 本机 git 推送坑（codeup）
- 现象：`git push codeup` 报 `Host key verification failed`，但命令行 `ssh -T git@codeup.aliyun.com` 正常。
- 根因：shell `HOME` 为空，Git 派生 SSH 按乱码路径推断 `~/.ssh`，读不到私钥与 known_hosts。
- 解法：推送时显式 `GIT_SSH_COMMAND`（ssh 全路径 + `-i` 私钥 + `-o UserKnownHostsFile=` + `accept-new` + `IdentitiesOnly=yes`）。详见选型文档 8.12 节。
