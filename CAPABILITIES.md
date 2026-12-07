# 能力接入登记表（AI 交付军团 / 2026-12-04）

给所有 agent 的操作契约。**先读本表再动手**，避免同一件事被两个 agent 各做一遍、或把同名不同物的东西认错。

---

## 一、已接入并验证通过

### 1. 反 AI 味三件套（页面/版式体检）

| 项 | 值 |
|---|---|
| 状态 | 已接入，已实跑，已验证 |
| 规则仓库 | `F:\cc\products\design-skills\hallmark`（63MB）<br>`...\impeccable`（96MB）<br>`...\ai-design-skills`（0.2MB） |
| 检测器（唯一入口） | `F:\cc\products\design-skills\hallmark\skills\hallmark\scripts\sloplint.mjs` |
| 封装 skill | `C:\Users\李宜晋\Doubao\skills\anti-ai-slop\`（SKILL.md + `scripts\lint.ps1`） |
| 仓库副本 | `F:\cc\products\ai-legion-skills\skills\anti-ai-slop\` |
| 用法 | `powershell -File <skill-dir>\scripts\lint.ps1 -Target <html路径>` |
| 判读 | FAIL 数当验收证据；`48`=色值 token 化（存量债，不阻塞小改）；`54/63/67`=文案层 AI 味，随改随清 |
| 最近一次 | `legion\ui.html`：1075 → 1066 FAIL；20/27/33/34 清零 |

**别搞混**：
- 叫「hallmark」的东西是**规则仓**，不是脚本；脚本叫 `sloplint.mjs`。
- `ai-design-skills` 里只有 `landing-page-design` 与 `figma-designer` 两个 skill，没有检测器。
- `impeccable` 自带 `impeccable.cmd`（自包含二进制），但本机未装；目前只用它的命令清单当评审口径，**不要以为有可执行入口**。

### 2. HyperFrames（脚本 JSON → 9:16 动画视频 → MP4）

| 项 | 值 |
|---|---|
| 状态 | **已接进 8911**（`/api/viral/hf_*` 三个接口 + 出片台 ④ 按钮），已实跑出片 |
| 对外入口 | `POST /api/viral/hf_render {store}` → `{job}`；`GET /api/viral/hf_state?id=` 轮询；`GET /api/viral/hf_plan?store=` 先看脚本；`GET /api/viral/hf_health` 体检通道 |
| 实现文件 | `F:\cc\products\_dsh_home\legion\hf_film.py`（挂在 `viral.py` 的 `get/post` 里，不碰 289KB 的主文件） |
| 技能目录 | `...\workspace\.user_skills\hyperframes-video\`（`scripts\build_project.py` / `render.ps1`） |
| runtime（必需） | `F:\cc\products\_dsh_home\tools\hyperframes\node_modules\.bin\hyperframes.cmd` |
| 依赖 | Node v22.23.2、Chrome、ffmpeg/ffprobe `C:\Tools\ffmpeg\bin`、`F:\AI漫剧生产线\工具\py311\python.exe` |
| 任务机制 | 与爆款复刻同一个 `...\data\viral\jobs\hf-<时间>.json`，同一种轮询；服务重启丢线程，2 小时判死 |
| 成品落点 | `F:\AI军团成片\exports\HF-<店>-<job>\成片.mp4` + `cover.jpg`，出片台成片墙直接能看（`studio_videos` 已认 `HF-` 前缀） |
| 脚本生成 | 用 `get_facts(store)` 的真实店名/城市/人均/招牌/亮点/电话/地址，拼 hook → bullets → image → image → spec → end |
| 配音 | 每镜写一句 `say`，交给 `scripts\voice_direct.py` 按四层导演指令合成整条旁白（`zh-CN-YunjianNeural`，一句一次合成，不按词切）；按时长表回写场景 `start/duration` |
| 响度 | 渲染后 `loudnorm I=-16:TP=-1.5:LRA=11` 重编音频（`-c:v copy`），实测 -16.04 LUFS / TP -1.50 |
| 实测 | 宽馬记：26.5 秒 / 1080x1920 / 30fps / 14.2MB / aac 48k 立体声，check 0 error 8 warning，全链 108.6 秒（配音 ~25s + 校验 ~15s + 渲染 ~70s） |
| 样片库 | `GET /api/viral/hf_samples` → 9 个行业店的样片清单（kind/cat/stat/rows/成片直链）；出片台 ⑤ 按钮，带 `#samples` 打开自动展开。现役：山前咖啡（餐饮）/ 鹿山造型（美业）/ 城南汽修 / 富春精工（工业制造）/ 江岸力量（健身）/ 毛球宠物 / 洁净到家（家政）/ 小树学堂（教育）/ 样板店-潮汕牛肉火锅演示 |
| facts 可选字段 | `stat`/`stat_label`（首屏大数字与标签）、`price_say`（旁白怎么念价）、`rows`（spec 自定义行 [[标签,值]]，≤5 行）、`plate_kicker`、`spec_title`、`end_say`、`cta`、`imgs{hook,item,scene}`（显式指定三张底图）、`kind`、`sample`（样片，片上标“非真实门店”）、`mode`（`store` 到店版 5 镜 / `brand` 品牌片 3 镜：不报价、不出 spec、片尾只留品牌）、`brandline`/`brand_say`（品牌片标语与旁白）。缺省全部回退餐饮默认，老店不受影响 |
| 简单模式表单 | **全站唯一一套门店资料**：10 格——门店名（必填）/品类/城市/电话/地址/商圈/营业时间/人均/第一招牌/适合谁来，外加亮点每行一条；每格头顶都有小字标签（填上值也认得出）。点 ① 保存走 `save_facts` 合并写入（旧字段不丢），并留本机草稿 `st_draft`、刷新回来字段还在。手动挡 01 不再有输入区，只留「保存资料（同上）」「重新读取」 |
| 样片库行业谱系 | 14 个生意大类 / 42 个样片（新增工程施工、工业制造、专业服务、医疗健康、商贸物流、信息技术等 25 个行业），带大类筛选条、卡片排序与筛选项一致、品牌片名不带后缀、片内标「样片演示 · 非真实门店」 |
| 页内看片 | 样片卡 / 成片区的「看片」在页面内弹层播放（`#st-pv` + `<video id=st-pvv>`，`sPvV(url)` 自动播放），点空白或 Esc 关闭并释放视频；不再跳新窗口 |
| 点选持久化 | 样片卡选中态写 localStorage(`st_pick`)，重开页面仍亮 ✓ 并静默重填；点选不再强制滚动，选中条给「↑ 去改资料」 |
| 三步门禁 | 没填门店名 → ①②④ 按钮变灰（点了 toast 说明缺什么）；没亮点 → ③ 变灰。样片库 ⑤ 随时可开，只读不拦 |
| 片型 | 到店版 5 镜（钩子·卖点·现场·到店信息·收尾，带价格/电话/地址）；品牌片 3 镜（4s 定调 / 8s 现场 / 5s 品牌，不出价格）。样片库现有 9 个到店版 + 3 个品牌片（城南汽修/富春精工/毛球宠物·品牌片），`hf_samples` 每条带 `mode`，页面卡片标“到店片/品牌片” |

**别搞混（这里最容易出错）**：
- `hyperframes-video` = skill（脚本+模板）；`tools\hyperframes` = 渲染 runtime。**两个都在才跑得起来**。
- 命令行跑三个脚本必须**在 skill 目录内**执行；走 8911 接口时由 `hf_film.py` 自己设 cwd 和 PATH，不用手切目录。
- **check 别全帧硬跑**：30 秒片全帧 check 要 4 分钟以上（900 帧逐帧截图）。接口里是 `check --json --budget=240s` 只取报告，渲染时传 `-SkipCheck` 避免二次校验。有 error 直接不进渲染。
- **素材站网图一律不进片子**：`store_night / street / table / screen / lantern` 这批是别家店照片（带第三方水印），`hf_film._NET` 已屏蔽。文件名认不出来的（拍到隔壁招牌、带版权水印），写进素材目录的 `_ban.txt`（一行一个文件名），`_pick` 会跳过。
- **AI 生成的门头图不当"到店"特写**（店招字会错）；只当结尾压暗背景，且首镜标"画面为示意图，实拍后重出"。
- **样片别冒充真实客户**：`sample: true` 的店，首屏固定标"样片演示 · 非真实门店"、片尾 site 带"样片演示"，对外演示可以，别当案例证据。
- **save_facts 是合并不是覆盖**（2026-12-04 修）：三步区只提交 name/highlights/city/avg/sig 5 个字段，早先整份写回会把 addr/hours/rows/imgs 洗掉。改代码或加字段后要回头核 `_facts.json` 还在不在。
- 项目目录名用 ASCII（`proj`），成片文件名可以用中文。
- `build_project.py` 已扩了 `bg` 字段（场景可带底图 + `.bg-veil` 压暗 + 9 秒 1.07→1.0 推镜）。压暗三段定为 0.86 / 0.64 / 0.90：再浅一点，底图上的金色序号与灰字就过不了 WCAG AA（实测报 2 error）。不带 `bg` 的老脚本输出不变。
- **配音别整段丢 TTS**：一句一次合成；`voice_direct.py` 每段自带 0.6–1.0s 静音，脚本已削，别自己再拼；音高跨句差值别超 2Hz。
- 没声音时先看 `hf_state` 的 `voice/voice_msg` 字段，不要怀疑渲染：渲染只负责画面，音轨是配音那一步产出的。

### 3. 8911 页面质量修补（本轮已上线）

| 项 | 值 |
|---|---|
| 状态 | 已上线（重打包 2026-12-04 10:39） |
| 源码 | `F:\cc\products\_dsh_home\legion\ui.html` |
| 生效链 | 改源码 → PyInstaller 重打包 `dist_pack` → 覆盖 `dist_funnel` → 守护拉起（约 25s） |
| 已完成 | `overflow-x:clip`、prefers-reduced-motion 兜底、24 个 svg 补 aria、focus 改 outline、p-coop 删 9 个装饰点、副标题去中点串 |
| 代码 sha | codeup `996c1de` |

**别搞混**：`_dsh_home\legion\` 是源码，`dist_funnel\AI交付军团.exe` 是运行体。**只改 ui.html 不重打包，页面上看不到任何变化**。

### 4. H3 音驱动数字人（照片 + 人声 → 口播片）

| 项 | 值 |
|---|---|
| 状态 | 已接入，已实跑，已出片（2026-12-05） |
| 封装 skill | `...\workspace\.user_skills\h3-digital-human\`（SKILL.md + 5 个脚本） |
| 仓库副本 | `F:\cc\products\ai-legion-skills\skills\h3-digital-human\` |
| 引擎 | MiniMax H3（海螺）`minimax_h3_ref2va_pruned_int8_convrot` + turbo 8step LoRA，**音画联合 latent** |
| 服务 | ComfyUI 8190（`main.py --listen 127.0.0.1 --port 8190`），pid 46632 |
| 一条命令生成 | `& $py submit_h3.py --image shop_owner.png --audio vo1.mp3 --length 90 --wait` |
| 一条命令收尾 | `.\compose.ps1 -Video <mp4> -Audio vo_clean.wav -OutDir .\out -Name 门店老板口播` |
| 一条命令体检 | `& $py qc.py --video <mp4> --ref-audio vo1.mp3` |
| 实测 | 768×768 / 24fps / 90 帧 / 3.75s：**224 秒**出片；超分 1080 135 秒；成片锐度 86.4、机位漂移 1.7%、音轨 r=1.000 零滞后 |
| 成本 | 本地零积分 |

**别搞混 / 别走回头路**：
- H3 只当**画面引擎**。它输出的音轨是 audio VAE **重建**的（与原声逐样本相关 r=-0.017），必须换成原声，再套 `voice_clean.py`。
- **尺寸只给 768×768**。1024 会让 H3 自己推镜成大特写；方图塞 768×1344 会横向压 43%（`_resize(...,"disabled")` 直接拉伸）。
- 提示词不写 `locked-off static camera / no zoom / no push-in`，H3 自带缓推，5 秒里后 2 秒脸怼镜头。
- 工作流必须接 `CreateVideo` 再进 `SaveVideo`，漏了报 `video, received_type(IMAGE) mismatch input_type(VIDEO)`。
- 竖版合成时 `color` 源必须写 `r=$Fps`，否则默认 25fps 把整条 overlay 拉成 25fps（音画 4% 加速）——compose.ps1 已修。
- 素材若静音段样本精确为 `0.000000`，那是 TTS：后处理只能改造听感，**韵律改不掉**，根治靠真人录音或 CosyVoice2 克隆（`F:\cc\vp\models\CosyVoice2-0.5B` + `tts_venv` 已备好，待真声样本）。
- 已判废的路线：MuseTalk（照片只重绘 256×256 面区，嘴假）、LongCat（单图 AI 味重）、LatentSync（需 18GB，16G 跑不动）、1024 方图（推镜）。

---

## 二、评估过、明确不接

| 项目 | 结论 | 原因 |
|---|---|---|
| Matt Pocock 技能包 | 不接 | TypeScript 类型训练，与业务无关 |
| Orca / T3 Code | 不接 | AI 编程工作台，我们不靠卖 IDE |
| agent-desktop（Vercel） | 暂以现有替代 | 本机已有 computer_use，等需要稳定 GUI 自动化再上 |
| Cloudflare 安全审计 | 待评估 | 8911 暴露局域网，先做端口鉴权比接审计工具更划算 |
| VoiceStudio（本地配音） | 待评估 | 现用 MiniMax 原生音轨 + 四层导演指令；缺的是音色克隆，接它需先确认显存共存 |

---

## 三、端口与进程归属（别开错服务）

| 端口 | 归属 | 备注 |
|---|---|---|
| 8911 | 生产入口（exe 内置 ui.html + viral API） | `/api/health` 为准 |
| 8898 | 军团协作台接口层（p-coop 数据） | 页面 2.1s 首屏慢在这里 |
| 8920 | 手机端服务（legion_mobile） | `/` 只回 31 字符，不是网页入口 |
| 8188 | ComfyUI（本地出图/动镜） | 动镜走 `motion_*` 接口 |

## 四、三个"动镜/出片"别串线

| 名字 | 干什么 | 位置 |
|---|---|---|
| `viral_motion.py` + `motion_*` 接口 | 给爆款复刻的**单个槽位**做图生视频（H3） | legion\viral.py 内嵌模块 |
| `viral_mix.py` | 把槽位/片段**合成成片**（含音效、字幕、推近） | legion\viral_mix.py |
| HyperFrames | 用**脚本 JSON** 出信息型宣传片（不是复刻爆款） | `hf_film.py` + `tools\hyperframes`，接口 `hf_*` |

同一条片子不要同时走 mix 和 HyperFrames，产物口径不一样。
HyperFrames 的成品前缀是 `HF-`，mix 的是 `REEL-`，看目录名就能分清。

---

## 五、下一步唯一动作

宣传片已经有画面也有旁白，缺的是**门店自己拍的素材**：宽馬记只剩本机 AI 示意图可用（门头、挂肉、切肉、蘸料），墙上那条别家招牌/带版权水印的图已经进了 `_ban.txt`。等客户补一张门头 + 一张满桌实拍，替换后重出一次，这条片才算能直接投。

---

## 六、爆款复刻页体检（2026-12-04 本轮）

页面 `http://127.0.0.1:8911/?p=viral`，接口前缀 `/api/viral/*`。本轮在内置浏览器 + 接口双通道逐块走查，修掉 9 处，其中 2 处会直接卡死客户出片。

### 6.1 现在的行为（改完的）

| 场景 | 现在的表现 |
|---|---|
| 门店有素材、点「版式出片」 | 文案质检过 → 素材预检过 → 渲染 → 画面质检，约 217 秒出 57 秒片 |
| 门店没素材、点「版式出片」 | 0.5 秒拦下：「还差素材，没出片：还缺 N 个画面：挂肉/切肉、门头…（先去 02 传素材；只想看文案效果，改用「存成脚本并出片」）」 |
| 素材文件名带槽位名 | 直接钉进对应槽（door.jpg→门头、cut.mp4→明档切肉、plates.jpg→满桌菜…），不再靠 OCR 猜 |
| 一张图被多个槽用到 | 自动换取景位与推拉力度（4 档 fx/fy/zoom），成片里不会出现同一帧两次 |
| 素材带别家招牌/水印 | warn 里点名到槽位：「门头 素材（door.jpg）：画面里有别家招牌/水印的字」 |
| 模板列表默认排序 | 钩子优先 + 原片 12–90 秒优先 + 用过次数少优先（现在第一条 #2，不是空钩子的 #21） |

### 6.2 改动清单

- `legion/viral_qc.py`：正文镜头共用 7 字即拦 → 10 字才拦，7–9 字降为提示（完全重复与 85% 相似仍拦）。
- `legion/viral.py`：素材预检提到渲染前；`_SLOT_CN` 槽位中文映射（10 项）+ `_slot_cn/_slot_cn_list`；`slot_audit`/`fill_reel`/`qc.md` 提示全中文并去重；`_semantic_overrides` 加文件名钉槽位；同图多槽取景差异化；`material_qc` 占位话术改人话；`/api/viral/list` 模板排序重排。
- `legion/ui.html`：前端区分 `stage==='material'`（显示「还差素材，没出片」而不是「质检拦下」）；上传区提示「10 个画面至少备 8 个」。
- `build/AI交付军团.spec`：`collect_all('pyJianYingDraft')` 收数据文件（剪映草稿功能必需）。

### 6.3 部署两条硬规矩（本轮踩了两次）

1. `LegionKeepAlive` / `LegionWatchdog` / `LegionAuto` 会在你打包那 60 秒里把旧 exe 拉起来，`Copy-Item` 报占用后 PowerShell 不会中断，会接着启动旧版，`/api/health` 照样 ok —— 假上线。正确做法：循环抢窗口，`taskkill /F /T` 全部 → 250ms 内 `Copy-Item -ErrorAction Stop` → 成功即 break；Copy 成功才算部署成功（守护重启时加载的已是新 exe）。
2. spec 打包的是 .py 源文件，PyInstaller 不校验语法，源码有语法错照样 `Build complete`。打包前必须 `python -m py_compile legion/*.py` 并 `if rc -ne 0` 直接退出。

### 6.4 已知限制（未改，需拍板）

- 模板池混着建站业务的片（#2「无询盘钩子版」是官网询盘话术），餐饮店选中会跑偏；要不要加业态标签筛选，待定。
- 样板店这套演示素材本身带别家招牌字（马記海鲜 / 携程社区 / 水牌电话），OCR 会报 4 处，真客户素材不会有这问题。
- 打包体积 161MB（pyJianYingDraft assets）。
- 原片/模板去重只在接口输出层折叠，库内 22 原片 / 21 模板未清理。

---

## 七、真实爆款复刻验证（2026-12-04 第二轮）

上一轮拿自家样片当"爆款原片"，不成立。本轮改用抖音真实爆款，把 `01 拆一条 → 建模板 → 套门店 → 出片` 完整跑一遍。

### 7.1 真实样本与拆解结果

| 原片 | 真标题（CDP 取，页面现在显示这个） | 拆解结果 |
|---|---|---|
| 7712692417002768763 | 他们怎么都跟托一样啊？？？ #天冷吃点啥 #牛骨火锅 | 114.29s / 1080x1920 / 15 镜 / 718 字口播 / 23 秒拆完 → 模板 #27 |
| 7714854690323989179 | 今天探的是牡丹园开了好多年的火锅店 #你记忆里的老店还在吗 | 83.29s / 1024x576 / 12 镜 / 40 秒拆完 → 模板 #28 |
| 7713595420513927845（5.2s / 21.4 万赞） | — | 直接拦："这条原片只有 5 秒，太短" |

### 7.2 本轮修掉的缺陷（12 条，均有复现证据）

1. 下载无音轨（CDP 抓流撞上抖音"音轨比画面晚一步"）→ 多收 8s + play 推进 + `_has_audio` 落盘校验。
2. ASR 幻觉（纯音乐片被听成"请不吝点赞订阅转发打赏"）→ `_ASR_HALLU_RE` 过滤。
3. exe 内 ASR 退回 small（`fw_asr.py` 没打进包，`__file__` 在 `_MEI`）→ spec datas 补，修后 word_ts 可用、错字消失。
4. 末镜零长（`_merge_cuts` 尾部重合）→ 过滤 `len<=0.05` 并重编号。
5. 钩子过长（原片首镜 8s/67 字）→ `_hook_cut` 26 字截断。
6. body 撞句与脏标点 → `_tidy_say` + `_dedup_says`。
7. **钩子套路不跟随原片**（原片是质疑型"他们怎么都跟托一样"）→ `_hook_style` 判定 + `_question_hook` 强制质疑型开口；成片首句实测"都说鲜切吊龙跟网上拍的一样，真的假的，我去吃了一趟"。
8. 页面传门店名（字符串）直接崩：`fill` 报 `dictionary update sequence element #0`、`reel` 报 `'str' object has no attribute 'get'` → `_norm_shop` / `fill_reel` 支持门店名 → `_facts.json`。
9. 原片标题显示缓存 hash（分享页无 `<title>`）→ CDP 写 `cache/<sha1>.title.txt` 侧车；存量 #27/#28 回填真标题。
10. 大字顶框（"跟网上拍的一样"被切半截）→ `viral_kinetic` `sc_hook` 按宽度缩字号 + 钩子断 4 行；`sc_outro` 店名同样自适应。
11. keepalive 每分钟拉源码 `legion.py` 与部署 exe 抢 8911（17:12 出片中断的真因）→ 改成先清 exe 再单实例起 exe。
12. 清脏数据：`viral_src` 23/24/25/26（5.2s 幻觉片、旧小模型版）、`viral_tpl` 24/25/26。

### 7.3 成片证据

`REEL-src-verify-reel-20261204-172605`：57.56s / 1080x1920 / 117.9MB / 带 aac / 10 镜 194 字 / QC ok / 黑帧 0.0s / 均值 -16.7dB。抽帧 `F:\tmp\viral_chk3\strip.jpg`。

### 7.4 仍存在的限制

- 演示素材 `door/plates/sign_cta` 是网上抓的别家店图（画面有 KOWLOON、马記海鲜、携程水印），QC 报警。交付真实门店前必须换门店自拍；本地 SDXL 出"中式火锅门头"效果不稳（出了一张欧洲街景，弃用），素材这一环建议走客户自拍上传。
- 抖音原片只有 CDP 抓流一条可用通道（yt-dlp 无 cookie 被风控、iteminfo/detail 返回非 JSON）。
- 出片是同步长任务（约 210 秒），HTTP 前端偶发断连；要做后台任务化（提交即返回 + 轮询）。
### 7.5 追加修复（2026-12-04 18:10）

- 视频素材底部原片硬字幕重影：`viral_mix.Clip.frame()` 与 `viral_reel.Clip.frame()` 统一裁底部 12%。实测第 11 版成片「排队前的宽马记更幸福的事了吧」消失，底部只剩自家字幕条。
- 注意：`clip_hard_sub` 的 OCR 检测只能兜一部分（字幕只在个别时段出现时抽 3 帧会漏），渲染层裁切是最终兜底。

## 八、对照全网方案后的三处架构升级（2026-12-04 18:30）

### 8.1 抖音取片换 detail 通道

学别家结论：yt-dlp / TikTokDownloader / douyin-downloader 都被 a_bogus / msToken 签名墙拦住；Douyin_TikTok_Download_API、douyin-dl-user-js、video-reader-mcp 最后都落在作品 `aweme/detail` 的 JSON 上。

实测否掉：桌面分享页是纯 SPA 壳（72KB，无 `_ROUTER_DATA`）；手机 UA 拿到的 `_ROUTER_DATA` 只有 1.3KB 的 pageInfo，没有 videoInfoRes 和 play_addr。

现在的做法：`_dy_detail_via_cdp()` 用 CDP 监听页面自己发出的 `aweme/v1/web/aweme/detail` 响应，`Network.getResponseBody` 取 JSON——一次拿到 desc / duration / 宽高 / 3 条无水印 play_addr / BGM / 点赞评论转发 / 作者。`_dl_http()` 多 CDN 轮换下载。`fetch_url` 优先级：detail → 媒体分片流 → yt-dlp。

副作用（正向）：不再需要「多收 8 秒等音轨 + play() 催播 + 标题侧车」，标题直接是真 desc，不再出现 hash 标题。

### 8.2 模板 Viral DNA

`_dna()` 把「像不像」变成可核对的数：钩子类型/字数/秒数、镜/10s 与均镜长、前 3 秒切镜数、词锚点（按镜统计、≥3 镜）、五段情绪曲线、CTA 类型、字幕字密度、topics（真标题话题标签）、verdict（值不值得复刻、建议出多长）。

写入 `viral_tpl.beats` 的 `dna` 键，`/api/viral/list` 下发，页面模板卡渲染成一行标签 + 一句结论。存量模板已全量回填。

### 8.3 出片后 DNA 对账

`fill_reel` 出片后算本片节奏与模板 DNA 逐项比，写进 `qc.json` 的 `dna_ref` 与 `warns`，例：`节奏：原片 1.4 镜/10s，本片 1.7 镜/10s（1.2 倍）`。差异进报告，不再只靠主观"像不像"。

### 8.4 已知边界

- 取片仍只有 CDP 一条通道；`api.douyin.wtf` 公共 API 与 Playwright 兜底未接。
- 真实探店爆款普遍 0.6–1.7 镜/10s（慢 vlog）；门店只有 10 组素材时，压成 57 秒必然快 1.2–2.5 倍，这是素材量问题，参数改不了，DNA 现在会写进报告。

## 九、兜底取片通道（不依赖本机调试口）

抖音原片此前只能靠本机 Edge 的 9222 调试口取。客户机不开调试口就拆不了片，这是交付阻塞项。本轮补齐。

**接口取舍**：yt-dlp（无 cookie 报 Fresh cookies）、Douyin_TikTok_Download_API（自算 a_bogus）、douyin-dl-user-js（页面内同源请求）、video-reader-mcp（解析页面内嵌 JSON），最后都落在 `/aweme/v1/web/aweme/detail` 这一条接口上，差别只在谁去发请求。所以兜底不需要新接口，只需要一个不需要用户开调试口的浏览器。

**三段实现**：
- `_find_browser()`：`LEGION_BROWSER` 环境变量 → `ms-playwright/chromium-*/chrome.exe` → 本机 Chrome → Edge，按序取第一个存在的。
- `_browser_up(port)`：9222 在跑就用（登录态最好），否则 Popen 一个 `--headless=new` 实例（桌面 UA + `--disable-blink-features=AutomationControlled` + 独立 user-data-dir），探测 `/json/version` 就绪。`_browser_down()` 收尾。
- `_trace()`：逐步写 `data/viral/trace.log`。成品 exe 看不到堆栈，这是定位「崩在第几步」的唯一手段。
- `LEGION_CDP` 可配首选端点；detail 返回新增 `chan`（`cdp9222` / `selfbrowser`），落 meta 便于排查。

**本轮挖出的真根因**（此前一直被掩盖）：
1. 打包环境 `E:\py311` 未装 `websocket-client`，spec 的 `hiddenimports` 也没收 → 成品 exe 里 detail 通道自上线起就没真正执行过（端到端跑通的是源码脚本）。表现是 parse 直接 http=000 断连、trace 停在 `No module named 'websocket'`。
2. detail 失败后回落 `_dl_ytdlp`，用 `[sys.executable, "-m", "yt_dlp"]`——成品里 `sys.executable` 指向 exe 自身，等于起一个新实例抢 8911 端口并弹浏览器。

**修法**：spec 加 `collect_submodules('websocket')`；`E:\py311` 装 `websocket-client 1.9.2`；`_dl_ytdlp` 在 `sys.frozen` 时直接跳过并落 trace。

### 9.1 实测数据

| 场景 | 耗时 | 结果 |
|---|---|---|
| 源码 · 死端口 · detail 单测 | 8.8s | 92.95s / 2160x3840 / 3 条直链 / chan=selfbrowser |
| 成品 · 9222 通 · parse | 25.3s | 13 镜，真标题含 5 个话题标签 |
| 成品 · 无 9222 · parse | 27.8s | 自起 9333 第 1 次探测就绪，下载 25.87MB 有音轨 |
| 建模板 | - | tpl#31 DNA：hook default/26字、pace 1.4 镜/10s、cta 无、topics 5 |

### 9.2 边界

- 客户机需装过 Chrome / Chromium / Edge 任一；都没有时抛中文错并提示「另存 mp4 → 上传」。
- 每次拆片起一次浏览器，约多 4 秒；`browser_profile` 常驻，cookie 可复用。
- 「像不像」的节奏差仍由素材量决定（门店 10 组机位 vs 原片慢调 vlog 1.4 镜/10s），本轮未解决。

## 十、逐梦三件套出成片（2026-12-05 实跑）

| 项 | 值 |
|---|---|
| 状态 | 已接入，已出真片，量片已跑，**不过 5 项已如实记录** |
| 封装 skill | `F:\cc\products\ai-legion-skills\skills\zm-film-produce\`（`SKILL.md` + `scripts\{gen_bed,mix_sfx,mix_sfx_duck}.py`）<br>同步副本：`...\Profile 3\...\.user_skills\zm-film-produce\` |
| 上游工具 | `C:\Users\李宜晋\.agents\skills\zm-promo-freedom\tools\`（new_video / zm_film_check / zm_sfx_synth / zm_au / zm_check …） |
| 渲染环境 | `C:\Users\李宜晋\zm-work\zm-promo-freedom\remotion\node_modules`（185 包 + chrome-headless-shell）；新片建 junction 复用，不必重装 |
| 许可红线 | 可自用/给客户商用；**禁止转载、再分发、打包进其他产品/课程、出售、公开发布修改版、用于训练 AI**。故军团侧只做编排层，不复制作者源码 |
| 首支成片 | `C:\Users\李宜晋\zm-work\zm-promo-freedom\films\youxin_ai_site\out\佑心宁容_建站获客_30s_1080p.mp4`（16.46MB / 1920×1080 / 30fps / 900 帧 / 30.1s / mean −13.0dB） |
| 量片口径 | `zm_film_check.py --film <mp4> --nobgm <纯音效wav> --beats beats.json --mood 中` |

**三条最容易踩的**：
1. `--nobgm` 必须给**纯音效版**（不是静音版），否则"音效比音乐高 dB"全判 0。
2. 音效时间写成 `帧号/30 − 1/30` 对齐切点帧；按"感觉"写会偏 0.1s 出窗口，量片判"画面 ±2 帧内没有硬的一下"。
3. `<Sequence>` 内 `useCurrentFrame()` 返回局部帧，按全局拍号写的 `at` 会全错位 → 改用自写条件渲染组件，子组件统一取全局帧。

**别搞混**：`promo-film` 是镜头卡+验收方法库（写什么），`zm-film-produce` 是可执行的出片流水线（怎么渲出来），`hyperframes-video` 是 9:16 HTML 动画另一条路线。

## 十一、数字人讲解版（全屏→圆形PIP）（2026-12-05 实跑）

| 项 | 值 |
|---|---|
| 状态 | 已接入，已出真片，qc 机检全过，抽帧人工目检过 |
| 封装 skill | `F:\cc\products\ai-legion-skills\skills\dh-explainer\`（`SKILL.md` + `scripts\dh_pipeline.py` 11 段stage + `templates\DhExplain.tsx.tpl` + `examples\`）<br>同步副本：Profile 3 / Profile 2 `.user_skills\dh-explainer\`、`C:\Users\李宜晋\Doubao\skills\dh-explainer\` |
| 版式 | 1920×1080 / 24fps / 720 帧 / 30.000s；0–7.5s 数字人全屏 + 左侧主张卡；180 帧起左下圆形 PIP（直径 256，圆心≈(200,852)，露出原帧 73%）；底部 54px 衬线字幕，关键词青色 #35D0E0 |
| 首支成片 | `...\films\youxin_ai_site\out\佑心宁容_建站获客_30s_数字人讲解版_1080p.mp4`（21,759,741 B / −15.2 LUFS / TP −1.6 dBFS / 语音频带相关 r=0.982） |
| 语音 | edge-tts `zh-CN-YunjianNeural`，rate +2% / pitch −3Hz，8 句 29.292s（703 帧） |
| 数字人 | 本地 ComfyUI RealVisXL 768 方图锚图 + H3 8 条片段，全片同 seed 771206；H3 音轨全丢 |
| 机检口径 | 时长±0.05s / 帧数=时长×fps / 响度 −17…−14 LUFS / TP ≤ −1.0 / **语音频带 300–3000Hz 包络相关 r ≥ 0.90** |

**四个必须知道的**：
1. **sidechaincompress 会吞人声**：同一路 `[vo]` 同时接 main 与 sidechain 时，输出只剩底乐，成片与配音相关 r=−0.04，但耳朵听着"有音乐"。正确链：`[0:a]volume=0.30` + 人声独立 `amix`。
2. **H3 会重绘锚图的脸**：不同 seed 的 8 条不是同一张脸，全片必须同 seed。
3. **开场淡出会露出底层主片旧字幕**：全屏→PIP 必须硬切（`if(f>=introEnd) return null`，opacity 固定 1）。
4. **口播超长先砍字再提速率**：8 句 −4% 时 35.7s > 30s；单句超 124 帧（5s）必须拆句。

**别搞混**：`h3-digital-human` 是单条数字人片段的生成与验收（怎么让这张脸说话），`dh-explainer` 是把它编排进一条已有成片的版式流水线（怎么让讲解和主片同屏），`zm-film-produce` 是没有人物出镜的节奏床/音效/渲染线。

## 十二、抖音账号拆解（输入账号 → 报告）（2026-12-05 实跑）

| 项 | 值 |
|---|---|
| 状态 | 已接入，端到端跑通：19 条作品 / 250 条评论 / 6 条完整转写，产出 Markdown + HTML 两份报告 |
| 封装 skill | `F:\cc\products\ai-legion-skills\skills\douyin-account-audit\`（`SKILL.md` + `scripts\dy_collect.py` + `scripts\dy_asr.py` + `scripts\dy_analyze.py`） |
| 首个样本 | 会偷懒的程序员阿语（ai_coder_wang，9,332 粉）：最高单条 8,941 赞 / 7,305 藏（藏/赞 0.82） |
| 交付物 | `C:\Users\李宜晋\Doubao\chats\2026-10-27\new-chat\会偷懒的程序员阿语_账号拆解报告.md` / `.html` |
| 链路 | 主页/作品/短链 → 拦 `aweme/post` 出作品清单 → 拦 `comment/list` 后复用签名分页翻评论 → `play_addr`+cookie 直链下载 → SenseVoice+VAD 转写（长段切 ≤6s 保时间点）→ 规则化拆解出报告 |
| 关键实测 | ①`yt-dlp` 现要求登录态（Fresh cookies），下载必须走 `play_addr` + `Cookie` + `Referer`；②首屏评论只发 `count=5`，复用带 `a_bogus` 的 URL 改 `count=50&cursor=N` 用页面 fetch 翻页有效；③作品页作者区 `[data-e2e="user-info"] a[href*=/user/]` 可直接读 href，比 click 稳 |
| 死路（勿重试） | 抖音号直连 `douyin.com/user/<抖音号>`（空壳页）、`iesdouyin/share/video` SSR 取作者、免登录搜索页、免登录拦 `aweme/detail` |
| 边界 | 未登录：评论只能到首屏附近（本机翻到 50–100 条）；抖音号必须换成主页分享链接；爆款判定为相对口径（赞 ≥ max(中位×2,300)） |

**能力定位**：这是"内容侧对标研究"的入口，不做发布与投放。拆完对标号 → 出选题与二创脚本 → 交给 `local-biz-video`（实拍成交片）或 `dh-explainer`（数字人讲解版）落地。

### 12.1 行业版（2026-12-05）

单号拆解之上加行业层：`--industry <行业>` + 3–5 个同行链接 → 行业爆款公式、选题清单、可直接开拍的制作单。
- 行业档案 `industries.json`：装企/建材家居/美业/教培/餐饮/汽修/农资/通用，字段 core_pain / hook_material / topics / forbidden / cta / checklist（指向 local-biz-video 分行业清单）。
- 脚本 `scripts/dy_industry.py`、入口 `run_industry.ps1`。
- 首次实跑：装企 3 号（宝坻装修小刘 2.0万粉、大背头老吴 1.0万粉、南康电工吴师傅 3,910 粉），59 条作品、3 条爆款；结论：同行爆款 126s 中位、3/3 结尾无承接，留资是空位。
