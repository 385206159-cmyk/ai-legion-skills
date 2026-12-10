---
name: edit-craft
description: 剪辑与成片手艺规范：把一堆素材/卡片/数字人片段拼成能发的竖版短视频。用户说剪一下、把片子拼起来、节奏太拖、字幕怎么做、响度不对、封面糊、成片发抖、要批量出片时使用。
---

# edit-craft · 剪辑与成片

一句话：**剪辑不是把片段接起来，是控制"每 2—4 秒给观众一次变化"。** 文案决定看不看，剪辑决定看完不看完。

不负责：写文案与提示词（走 `prompt-craft`）、生成素材（走本机出图/出视频通道）。

## 一、开工前的素材规整（省一半返工）

1. **命名契约**：`<片id>_<镜号>_<版本>.mp4`，例如 `b04_s03_v2.mp4`。镜号必须是两位数，否则排序全乱。
2. **同规格**：拼之前所有片段统一到 `1080x1920 / 30fps / yuv420p / 48kHz 立体声`。不同帧率混拼，`concat -c copy` 直接花屏。
3. **代理**：超过 30 分钟的原素材先出 `-vf scale=720:-2 -crf 28` 代理剪，最后回套原片。
4. **帧率口径**：数字人 24fps（H3 90 帧 = 3.75s）与卡片 30fps 不要混在同一条时间线，先统一再拼。

## 二、时间线骨架（30—90 秒通用）

| 段 | 时长 | 任务 | 硬要求 |
|---|---|---|---|
| 钩子 | 0—3s | 代价/数字/反常识 | 第 0 帧就有字，不做淡入 |
| 展开 | 3—N | 每 6—8 秒一个信息增量 | 每条信息配一个画面变化 |
| 中段 | 主体 | 清单/坑/机制 | 相邻两个静态镜头是大忌，中间插一个动 |
| 收口 | 5s | 一句判断 + 一个动作 | 动作只给一个（收藏/评论/自测） |

**节奏判据**：把成片按 1 秒切帧看缩略图，连续 3 秒以上画面无变化，就是拖。

## 三、切点：只在"该切的地方"切

- **不切在语音中段**。切在句末或标点处，误差 ±0.05s 内肉眼看不出。
- **J-cut**：下一镜的声音提前 0.3—1.2 秒进来，画面后到。这是"专业感"最便宜的一招。
- **卡点**：BGM 有拍点时，画面变化落在拍点前 1—2 帧，不要落在拍点后（人耳感知有延迟）。
- **同机位两镜之间**必须换景别（中景→近景）或换信息，否则观众以为卡了。

## 四、字幕（多数人静音刷）

```powershell
# 位置：底部安全区之上，y≈1500/1920；字号 40—46；粗体；黑底或黑描边
# 每屏 ≤ 14 字，超过就换行；两行以上改为分段出现
```

- 字幕写**要点**，不逐字复刻口播——念的和看的一样，观众会走神。
- 字幕不能压到抖音底部 UI（底部 250px 留空）。
- 数字与单位不拆行（"3.75 秒"不能断在"3.75"后）。
- 打字机效果慎用：单条字幕超过 12 字时，逐字出现会拖慢理解。

## 五、转场：能不用就不用

- 硬切是默认。需要柔化时用 `xfade` 0.2s，只允许 `fade / smoothleft / smoothup`。
- 禁：爆炸、缩放旋转、模糊转场、闪白。这些是"新手味"的主要来源。
- 转场总时长不能吃掉内容：30 秒片里转场累计 ≤ 1.5 秒。

## 六、声音（决定"像不像成片"的一半）

| 轨 | 参数 | 说明 |
|---|---|---|
| 人声 | 主导，**-14 LUFS / TP ≤ -1.5**（抖音/视频号） | 站内长视频用 -16 |
| 底噪 | 极低，房间底噪 ≈ -87dB | TTS 静音段是绝对 0 时，一耳朵数字味，必须补 |
| BGM | 0.28（人声下 -11dB 左右） | 选纯器乐，先确认无歌词 |
| 拟音 | 中 | J-cut 提前 0.3—1.2s，填口播空白 |

```powershell
# 响度两遍法（先测后归，linear=true 优先，压不住再用增益+限幅）
& $ff -hide_banner -nostats -i in.mp4 -af loudnorm=print_format=json -f null -
# 读 input_i / input_tp / input_lra / input_thresh 后回填：
& $ff -y -i in.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=..:measured_TP=..:measured_LRA=..:measured_thresh=..:linear=true" -c:a aac -b:a 192k out.mp4
# linear 被峰限制时改用：volume=+XdB,alimiter=limit=0.80:level=false,aresample=48000
```

**别用的做法**：整条 `-af volume=3dB` 了事（会过峰）；只重编音频导致音画不同步（`-c:v copy` 才对）。

## 七、调色：一条片只做三件事

1. **统一**：所有镜头套同一组曲线/白平衡，跨镜 RGB 均值差控制在 ±3% 内。
2. **暗部抬起**：`curves=all='0/0.02 0.25/0.28 1/1'`，纯黑底会被 `blackdetect` 判成黑场（观众以为卡住）。
3. **肤色不动**：调色只动整体，不要单独拉饱和度；人脸一红就假。

## 八、导出规格（固定，不要临时改）

```
1080x1920 · 30fps · crf 16—18 · preset slow · yuv420p · aac 192k 48kHz 立体声 · faststart
```

```powershell
& $ff -y -i frames\%05d.png -i mix.wav -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p `
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart out.mp4
```

## 九、交付前机检（每条都跑，别靠眼睛）

```powershell
$ff='C:\Tools\ffmpeg\bin\ffmpeg.exe'; $fp='C:\Tools\ffmpeg\bin\ffprobe.exe'
# 1 规格
& $fp -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of default=nw=1 out.mp4
# 2 响度（-14 ±0.5，TP ≤ -1.5）
& $ff -hide_banner -nostats -i out.mp4 -af loudnorm=print_format=json -f null -
# 3 黑场（≥ 0.5s 报出来就是卡了）
& $ff -hide_banner -i out.mp4 -vf blackdetect=d=0.5:pix_th=0.10 -an -f null -
# 4 首帧有字 / 片尾无域名：各抽一帧看
& $ff -y -ss 0.05 -i out.mp4 -frames:v 1 f0.png
& $ff -y -ss <总时长-1> -i out.mp4 -frames:v 1 fe.png
# 5 抖动（同机位相邻帧结构相关，<0.90 说明画面在"呼吸"）
```

## 十、常见翻车与解法

| 现象 | 根因 | 解法 |
|---|---|---|
| 成片"发抖" | 逐帧重绘 / 时域平均叠影 | 数字人不要 tmix，raw 直接超分 |
| 字幕压到 UI | 底部没留 250px | 字幕 y ≤ 1500 |
| 花屏 | 混帧率 concat | 统一 30fps 再拼 |
| 声音发虚 | LUFS 太低（-22 常见） | 两遍 loudnorm 到 -14 |
| 片尾被限流 | 出现域名/二维码/点主页 | 只留品牌名 |
| 观众以为卡住 | 连续 3 秒静态 + 纯黑底 | 加推镜/加底噪/暗部抬起 |
| 数字不跳 | onUpdate 在逐帧 seek 下不触发 | 用静态真值 + 缩放入场 |

## 十一、与其他 skill 的接口

- 文案/提示词：`prompt-craft`（上游，先有稿再剪）
- 数字人素材：`h3-digital-human`；卡片动效：`hyperframes-video`
- 批量成片：工程化后一条命令复跑，禁止手工逐条剪
