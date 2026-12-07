# -*- coding: utf-8 -*-
"""把 H3 方图镜头 + 1080 超分帧 + 配音合成 1080x1920 竖版单镜。

排版口径（与 SKILL.md 排版节一致）：左对齐 LX=132；标签 30px / 金短线 2px /
主标 92px（6 字以内不超 116px）/ 副标 32px；人物占上 1080，下方面板用人物底纹
模糊压暗做肌理（禁止纯黑卡，blackdetect 会判黑场）；底部留 300px 避抖音 UI。

用法：
  & $vpy compose_vertical.py --raw <768帧目录> --hd <1080帧目录> --out <合成帧目录> \
      --label "富阳 · 中小企建站" --l1 "三个月，验收不过" --l2 "你什么都不用付" \
      --sub "工期 7–12 个工作日 · 域名服务器另算"
"""
import argparse, glob, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

F_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
F_REG = r"C:\Windows\Fonts\msyh.ttc"
BG = (11, 11, 13)
GOLD = (198, 164, 106)
GREY = (146, 152, 160)
WHITE = (242, 244, 246)
LX, W, H, PANEL_Y = 132, 1080, 1920, 1080


def font(p, s):
    return ImageFont.truetype(p, s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, help="768 原始帧目录")
    ap.add_argument("--hd", required=True, help="1080 超分帧目录")
    ap.add_argument("--out", required=True, help="合成输出帧目录")
    ap.add_argument("--label", default="")
    ap.add_argument("--l1", default="")
    ap.add_argument("--l2", default="")
    ap.add_argument("--sub", default="")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    hd = sorted(glob.glob(os.path.join(a.hd, "*.png")))
    raw = sorted(glob.glob(os.path.join(a.raw, "*.png")))
    if not hd:
        print("no hd frames"); return 1

    base = Image.open(hd[0]).convert("RGB")
    strip = base.crop((0, 1080 - 220, 1080, 1080)).resize((1080, 840), Image.BICUBIC)
    strip = ImageEnhance.Brightness(strip.filter(ImageFilter.GaussianBlur(52))).enhance(0.20)
    grad = Image.new("L", (1, 840), 0)
    for y in range(840):
        grad.putpixel((0, y), int(0 if y < 40 else min(255, (y - 40) * 2.6)))
    strip = Image.composite(Image.new("RGB", (1080, 840), BG), strip, grad.resize((1080, 840)))

    for i, fp in enumerate(hd):
        fg = Image.open(fp).convert("RGB")
        if raw:
            rg = Image.open(raw[min(i, len(raw) - 1)]).convert("RGB").resize((1080, 1080), Image.BICUBIC)
            fg = Image.blend(fg, rg, 0.22)
        canvas = Image.new("RGB", (W, H), BG)
        canvas.paste(strip, (0, PANEL_Y))
        canvas.paste(fg, (0, 0))
        d = ImageDraw.Draw(canvas)
        d.line([(0, PANEL_Y), (W, PANEL_Y)], fill=(28, 30, 34), width=2)
        if a.label:
            d.text((LX, 1226), a.label, font=font(F_REG, 30), fill=GREY)
            d.rectangle([LX, 1284, LX + 68, 1286], fill=GOLD)
        if a.l1:
            d.text((LX, 1322), a.l1, font=font(F_BOLD, 92), fill=WHITE)
        if a.l2:
            d.text((LX, 1442), a.l2, font=font(F_BOLD, 92), fill=GOLD)
        if a.sub:
            d.text((LX, 1584), a.sub, font=font(F_REG, 32), fill=GREY)
        random.seed(i)
        px = canvas.load()
        for _ in range(9000):
            x = random.randrange(W); y = random.randrange(PANEL_Y + 40, 1560)
            r, g, b = px[x, y]; k = random.randint(-7, 7)
            px[x, y] = (max(0, min(255, r + k)), max(0, min(255, g + k)), max(0, min(255, b + k)))
        canvas.save(os.path.join(a.out, os.path.basename(fp)))
        if i % 15 == 0:
            print("frame", i + 1, flush=True)
    print("done", len(hd))
    return 0


if __name__ == "__main__":
    sys.exit(main())
