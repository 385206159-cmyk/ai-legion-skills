# 飞书推送（lark-cli）

## CLI 位置

```
C:\Users\<user>\AppData\Local\Doubao\User Data\Profile 2\sandbox_envs_dir\envs\<env-id>\override_dlcs\lark-cli.exe
```

env-id 因环境而异，脚本里写的是当前这台机器上已验证可用的那个。

## 找自己的 open_id

```powershell
& $CLI contact +get-user --as user
```

返回 `data.user.open_id`（本人）。没有 `contact +me` 这个子命令，别用。

## 发消息（给自己 / 给某人）

```powershell
Get-Content $mdPath -Raw -Encoding UTF8 |
  & $CLI im +messages-send --as user --user-id <open_id> --markdown -
```

- **必须走 stdin**（`--markdown -`）。`--markdown @F:\...` 会被路径白名单拒绝，允许的根只有：cwd、`~/AppData/Local/Temp`、`~/files`、`~/.doubao`、`~/.super_doubao`、`~/Doubao`、`~/doubao`。
- 中文内容先写成 UTF-8 文件再喂 stdin，不要用命令行内联中文（编码容易出问题）。
- 成功返回 `data.chat_id` 和 `data.message_id`；失败返回 `ok:false` 与 `error.hint`，按 hint 改参数，别猜。

## 粘性

`--as user` 表示用授权用户的身份发（单聊直接到本人），不需要机器人进群。发给自己等于建了一条个人的"日报收件箱"。
