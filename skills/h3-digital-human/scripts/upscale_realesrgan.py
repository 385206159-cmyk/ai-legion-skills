"""
RealESRGAN x4 逐帧超分（纯 torch，不依赖 basicsr / realesrgan 包）。

为什么自写：官方包要装 basicsr，会打坏 numpy / torchvision 版本；
这里只复刻 RRDBNet(64/23/32, scale=4) 的结构，权重直接 load。

用法：
  & $py upscale_realesrgan.py --frames <帧目录> --out <输出目录> --final 1080

实测（4070 Ti SUPER）：tile 256 + overlap 16，1.5 秒/帧，90 帧 135 秒。
锐度参考：lanczos 放大 1080 = 20.8；本脚本出 1080 = 97.8。

注意：超分后皮肤会过度平滑发塑料，合成时必须混回原帧 22% 细节（见 SKILL.md 第 5 步）。
"""
import argparse
import glob
import os
import sys
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.stdout.reconfigure(encoding="utf-8")

DEFAULT_WEIGHTS = r"F:\Comfy-Desktop\ComfyUI-Shared\models\upscale_models\RealESRGAN_x4.pth"


class ResidualDenseBlock(nn.Module):
    def __init__(self, nf=64, gc=32):
        super().__init__()
        self.conv1 = nn.Conv2d(nf, gc, 3, 1, 1)
        self.conv2 = nn.Conv2d(nf + gc, gc, 3, 1, 1)
        self.conv3 = nn.Conv2d(nf + 2 * gc, gc, 3, 1, 1)
        self.conv4 = nn.Conv2d(nf + 3 * gc, gc, 3, 1, 1)
        self.conv5 = nn.Conv2d(nf + 4 * gc, nf, 3, 1, 1)
        self.lrelu = nn.LeakyReLU(0.2, True)

    def forward(self, x):
        x1 = self.lrelu(self.conv1(x))
        x2 = self.lrelu(self.conv2(torch.cat((x, x1), 1)))
        x3 = self.lrelu(self.conv3(torch.cat((x, x1, x2), 1)))
        x4 = self.lrelu(self.conv4(torch.cat((x, x1, x2, x3), 1)))
        x5 = self.conv5(torch.cat((x, x1, x2, x3, x4), 1))
        return x5 * 0.2 + x


class RRDB(nn.Module):
    def __init__(self, nf=64, gc=32):
        super().__init__()
        self.rdb1 = ResidualDenseBlock(nf, gc)
        self.rdb2 = ResidualDenseBlock(nf, gc)
        self.rdb3 = ResidualDenseBlock(nf, gc)

    def forward(self, x):
        return self.rdb3(self.rdb2(self.rdb1(x))) * 0.2 + x


class RRDBNet(nn.Module):
    def __init__(self, nf=64, nb=23, gc=32):
        super().__init__()
        self.conv_first = nn.Conv2d(3, nf, 3, 1, 1)
        self.body = nn.Sequential(*[RRDB(nf, gc) for _ in range(nb)])
        self.conv_body = nn.Conv2d(nf, nf, 3, 1, 1)
        self.conv_up1 = nn.Conv2d(nf, nf, 3, 1, 1)
        self.conv_up2 = nn.Conv2d(nf, nf, 3, 1, 1)
        self.conv_hr = nn.Conv2d(nf, nf, 3, 1, 1)
        self.conv_last = nn.Conv2d(nf, 3, 3, 1, 1)
        self.lrelu = nn.LeakyReLU(0.2, True)

    def forward(self, x):
        feat = self.conv_first(x)
        feat = feat + self.conv_body(self.body(feat))
        feat = self.lrelu(self.conv_up1(F.interpolate(feat, scale_factor=2, mode="nearest")))
        feat = self.lrelu(self.conv_up2(F.interpolate(feat, scale_factor=2, mode="nearest")))
        return self.conv_last(self.lrelu(self.conv_hr(feat)))


def load_model(path, device="cuda", half=True):
    sd = torch.load(path, map_location="cpu")
    if "params_ema" in sd:
        sd = sd["params_ema"]
    m = RRDBNet()
    m.load_state_dict(sd, strict=True)
    m.eval()
    if half:
        m = m.half()
    return m.to(device)


@torch.no_grad()
def upscale_tiled(model, img, tile=256, overlap=16, device="cuda", half=True, scale=4):
    """img: float32 HxWx3 in [0,1] -> float32 (H*4)x(W*4)x3"""
    h, w, _ = img.shape
    out = np.zeros((h * scale, w * scale, 3), dtype=np.float32)
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            x0, y0 = max(0, x - overlap), max(0, y - overlap)
            x1, y1 = min(w, x + tile + overlap), min(h, y + tile + overlap)
            patch = img[y0:y1, x0:x1, :]
            t = torch.from_numpy(patch).permute(2, 0, 1).unsqueeze(0).to(device)
            t = t.half() if half else t.float()
            o = model(t).float().clamp(0, 1)[0].permute(1, 2, 0).cpu().numpy()
            ox0, oy0 = (x - x0) * scale, (y - y0) * scale
            ow = (min(w, x + tile) - x) * scale
            oh = (min(h, y + tile) - y) * scale
            out[y * scale:y * scale + oh, x * scale:x * scale + ow, :] = \
                o[oy0:oy0 + oh, ox0:ox0 + ow, :]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True, help="输入帧目录（png 序列）")
    ap.add_argument("--out", required=True, help="输出帧目录")
    ap.add_argument("--final", type=int, default=1080, help="最终边长；0 = 保持 4 倍原尺寸")
    ap.add_argument("--weights", default=DEFAULT_WEIGHTS)
    ap.add_argument("--tile", type=int, default=256)
    ap.add_argument("--overlap", type=int, default=16)
    ap.add_argument("--limit", type=int, default=0, help="只跑前 N 帧，用来先看效果")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    files = sorted(glob.glob(os.path.join(a.frames, "*.png")))
    if a.limit:
        files = files[: a.limit]
    if not files:
        print("没找到帧"); return 1
    if not os.path.exists(a.weights):
        print("权重不存在:", a.weights); return 1

    from PIL import Image
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("device", device, "frames", len(files), flush=True)
    model = load_model(a.weights, device=device, half=(device == "cuda"))

    t0 = time.time()
    for i, f in enumerate(files):
        arr = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) / 255.0
        big = upscale_tiled(model, arr, tile=a.tile, overlap=a.overlap,
                            device=device, half=(device == "cuda"))
        im = Image.fromarray((big * 255.0 + 0.5).astype(np.uint8))
        if a.final:
            im = im.resize((a.final, a.final), Image.LANCZOS)
        im.save(os.path.join(a.out, os.path.basename(f)))
        if i % 10 == 0 or i == len(files) - 1:
            el = time.time() - t0
            print(f"{i+1}/{len(files)} {el/(i+1):.2f}s/帧 剩余约{el/(i+1)*(len(files)-i-1)/60:.1f}min",
                  flush=True)
    print("done %.1fs" % (time.time() - t0), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
