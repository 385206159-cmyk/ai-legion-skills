# 数字人出图 / 口播提示词规范（佑心宁容业务号）

> 沉淀日期 2026-12-07。用途：本地 ComfyUI 出形象 → H3 驱动口播 → 超分合成。
> 结论来自实测对比：SDXL 768 直出 + 旧提示词 → 皮肤糊、蜡像感；1024 原生 + 本模板 → 通过 H3 后仍保留毛孔与皮肤颗粒。

## 一、形象提示词：五层结构，缺一层就假

按顺序拼接，一层都不能省。中文只是说明，实际写英文给 SDXL。

**1. 拍摄类型（决定"像不像照片"）**
`RAW documentary photograph, unretouched, no beauty retouching`
这三个词是分水岭。不写，模型默认往商业精修走，皮肤必被打磨。

**2. 人物身份（决定"像不像真人"）**
`chinese man, 35 years old, short messy black hair, clean shaven, lean build`
必须给：性别、年龄、发型、体型、面部特征（有无胡渣/皱纹/痣）。**不给年龄必出网红脸。**

**3. 皮肤质感（决定"真不真"，最容易被忽略）**
`visible skin texture with pores, fine lines and uneven tone, light stubble, natural subsurface scattering, subtle specular highlight on nose bridge and cheekbone`
- `pores` 毛孔、`fine lines` 细纹、`uneven tone` 肤色不均 —— 这三项是"真人"的证据。
- `subsurface scattering` 次表面散射 —— 让皮肤有皮下透光，不是塑料壳。
- `specular highlight` 高光位置 —— 有高光才有立体，否则是平面贴图。

**4. 光学参数（决定"是不是影棚证件照"）**
`shot on Sony A7R IV, 85mm f/1.8, shallow depth of field, soft directional daylight from camera left, fill light from right, catchlight in both eyes`
- 相机型号 + 焦段 + 光圈：模型对这个高度敏感，写了才出真实景深和镜头特征。
- 光要有方向（`from camera left`）+ 补光，单侧硬光会出恐怖片。
- `catchlight in both eyes` 眼神光 —— 口播视频里这一项决定"有没有活人眼神"。

**5. 场景与构图（决定"可信度"和"能不能口播"）**
`head and shoulders portrait, facing camera directly, calm confident expression, hands not in frame, clean composition with negative space on the left`
- **必须正对镜头**：H3 驱动时侧脸会导致口型错位。
- **手不入画**：AI 手是最大的破绽，且 H3 一动手臂就糊。
- **左边留白**：给卖点面板留位置，后期直接在左下方叠文案。

**负面词（固定不变）**
```
plastic skin, airbrushed, beauty retouch, smooth waxy skin, 3d render, cgi, anime,
illustration, painting, lowres, blurry, oversharpened, oversaturated, doll, mannequin,
deformed hands, extra fingers, watermark, text, logo, cartoon
```

**参数口径**：1024×1024 原生出图（RealVisXL 的原生分辨率就是 1024，768 直出本身就是糊的），steps 32、cfg 5.0、dpmpp_2m + karras。出图后裁头肩到 768 方图给 H3，**不要直接把 1024 塞给 H3**（H3 会自己推成大特写）。

## 二、驱动提示词（H3 motion 提示）：只描述"允许动什么"

固定用 `scripts/prompt_lock_nohead.txt`，核心是三句：
- 以首帧为准，机位、景别、光位不变；
- 头部完全静止，只允许嘴唇、下颌开合和自然眨眼；
- 不点头、不摇头、不侧倾、不前后移动、不含肩膀、不推拉镜头。

**为什么必须锁死**：H3 的自由度会拿去"表演"，一旦允许头动，逐帧位移就到 10% 以上，观感就是"人在晃"。宁可死板，也不要晃。

## 三、文案提示词：先营销结构，再写句子

一条能投流的业务口播，四句就够，每句一个职能：

| 句 | 职能 | 写法 | 忌 |
|---|---|---|---|
| 1 | 钩子：戳在场客户的真实焦虑 | 用老板自己的原话，不用行业术语 | 自我介绍、"大家好" |
| 2 | 痛点：把损失量化 | 给数字、给时间、给钱 | "很重要""越来越好" |
| 3 | 证据：给可验证的能力 | 出口行业数 / 语种数 / 上线时长 / 实测结果 | "专业团队""实力雄厚" |
| 4 | 动作：给下一步和门槛 | 明确到"点哪里、要多久、多少钱起" | "欢迎咨询" |

**给佑心宁容（44613067789）的三条现成结构：**

**A. 外贸独立站**
1. 买家搜到你之前，先看了三家同行。
2. 你连一个能收询盘的站都没有，等于把单让出去。
3. 227 个出口行业各一套整站，11 语种、询盘表单、HTTPS 独立域名。
4. 换你的品牌，48 小时上线，698 元起。

**B. SEO / GEO**
1. 客户现在不翻十页搜索结果了，他直接问 AI。
2. AI 答不出来你，你就是不存在。
3. 结构化数据、问答体内容、实体标记，让谷歌收得到、AI 读得懂。
4. 先做一次站内体检，出问题清单，再谈怎么修。

**C. AI 客服 / 小程序**
1. 晚上九点的询盘，第二天早上才回，客户已经在别家下单。
2. 询盘不是丢了，是没人接。
3. AI 客服 7×24 接询盘、筛意向、转到你微信。
4. 一周上线，先跑 30 天看转化再决定要不要续。

**配音口径**：不用本人声音。edge-tts `zh-CN-YunxiNeural`，rate −1%、pitch −3Hz，再过 `voice_clean.py --mode room` 加底噪和早期反射去 AI 味。**配音一旦改动必须重出 H3 画面**，音轨变了口型就废。

## 四、验收口径（不过就不发）

1. 逐段口型：|lag| ≤ 2 帧（83ms），corr ≥ 0.25。
2. 头部位移：横 / 纵 ≤ 6% 脸宽。
3. 段长 = 语音有效长度，**不允许段尾有 0.9s 无声空转**（这是"声音没了嘴还在动"的根源）。
4. 合成不许加时域噪点（`noise=allf=t`），那会让颗粒逐帧闪，观感就是"抖"。
5. 整轨 −16 LUFS、真峰 ≤ −1.5 dBFS；有配音必须有 BGM。
6. 画面内不烧 AI 生成字样。
