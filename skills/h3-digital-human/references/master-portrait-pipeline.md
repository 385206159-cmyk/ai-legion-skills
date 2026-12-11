# 数字人母版出图链路（当前最优）

> 实测 2026-12-11。目的：拿到「脸不走形 + 细节真实 + 1536 以上」的锚图。
> 这条链路已经跑通，参数照抄即可复现。

## 一、三级链路

```
Muse 出构图草稿（498×498，天花板）
   ↓ RealESRGAN ×4 超分 + 混回原图 22%
2048 干净底图（脸 100% 不变，细节受限于 498 源）
   ↓ IPAdapter Plus Face 锁脸 + RealVisXL 重生成
1536 高清成品（细节真实，脸由 IPAdapter 控制）
```

## 二、为什么要 IPAdapter，不要 img2img

img2img 靠 denoise 控制改动量：
- denoise 0.42 → 细节上来了，但骨相被改（下颌变方、鼻子变大、脸拉长）
- denoise 0.25 → 骨相守住，但细节提升几乎没有

这是死结。IPAdapter 换了机制：**用参考图提取脸部 embedding 注入注意力层**，
模型是"照着这张脸去画"，不是"在旧像素上改"，所以既能完整重绘细节，又能锁住身份。

## 三、ComfyUI 工作流（8190，实测 36 秒出 1536）

| 节点 | 关键参数 |
|---|---|
| CheckpointLoaderSimple | `RealVisXL_V4.0.fixed.safetensors` |
| IPAdapterUnifiedLoader | preset `PLUS FACE (portraits)` |
| LoadImage | 参考脸图，768×768，从母版裁头部区域 |
| IPAdapterAdvanced | weight **1.05–1.15**，`linear`，`concat`，start 0 / end 1，`V only` |
| EmptyLatentImage | 1024×1024 |
| KSampler① | 34 步，cfg 5.0，dpmpp_2m / karras，denoise 1.0 |
| LatentUpscaleBy | 1.5 |
| KSampler② | 26 步，cfg 4.5，denoise **0.42** |
| SaveImage | 输出 1536×1536 |

依赖（均已就位）：
- `models/ipadapter/ip-adapter-plus-face_sdxl_vit-h.safetensors`
- `models/clip_vision/clip_vision_h.safetensors`
- `custom_nodes/ComfyUI_IPAdapter_plus`

## 四、提示词（英文，直接抄）

正：
```
extremely tight headshot photograph, face fills most of the frame,
head and shoulders cropped just below the shoulders, asian man early 30s,
short black hair, light grey knit crewneck sweater visible at bottom,
plain seamless light grey background, soft frontal window light,
natural skin with fine visible pores, detailed eyebrows and eyelashes,
crisp focus on the eyes, neutral closed mouth, photorealistic,
85mm portrait lens, subtle film grain, high detail
```

负：
```
small face, distant, wide shot, full body, lots of empty space, hands,
arms crossed, plastic skin, airbrushed, waxy, blurry, lowres, cartoon,
illustration, cgi, painted, deformed, asymmetric eyes,
necklace, earring, jewelry, glasses, text, watermark
```

## 五、踩过的坑

- **不写 "tight headshot / face fills most of the frame"，模型默认给半身**，
  脸只占画面 20%，放大后脸部像素不够，等于白出。
- **负向必须写 `hands, arms crossed`**，否则默认给抱臂姿势，出现手指畸变。
- **负向必须写 `necklace, earring, jewelry`**，实测会凭空加项链。
- **weight 低于 1.0** 脸会明显变瘦变长；**高于 1.2** 会开始复制参考图的打光和瑕疵。
- 参考图要裁到只剩头和肩，带背景会让 IPAdapter 连背景一起抄。

## 六、验收

1. 1536×1536，脸占画面上半部 55% 以上
2. 眉毛根、睫毛、唇纹、针织织纹都数得清
3. 无项链耳钉、无手指
4. 与母版并排看，脸型、眼型、鼻型、唇形一致
5. 裁 768×768 喂 H3，头部不裁切

## 七、仍然存在的上限

IPAdapter 也不是 100% 复刻，是"很像的同一个人"。
真正 1:1 只能靠真人照片当参考图。
所以母版的根必须尽快换成真照片——换根之后，上述流程完全不变，只是参考图换成真脸。
