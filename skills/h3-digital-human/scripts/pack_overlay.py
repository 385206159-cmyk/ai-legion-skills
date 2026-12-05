"""
生成竖版 1080x1920 的文字包装层（透明 PNG），再由 ffmpeg overlay 到成片上。

用法：
  & $py pack_overlay.py --tag "富阳本地" --title "网站 + 获客" --sub "帮中小企业把客户找上门" ^
      --caption "我在富阳帮中小企业做网站获客" --cta "主页私信 · 免费出方案" --out layer.png

  再叠：
  & $ff -i 竖版.mp4 -i layer.png -filter_complex "[0:v][1:v]overlay=0:0[v]" -map "[v]" -map 0:a -c:a copy 成品.mp4

设计约束（已实测定版）：
  * 人物区从 y=0 起占 1080 高，文字层从 y≈1150 起，两者不重叠（人物 pad 到 y=120 会让金线压西装）。
  * 底部 1700～1920 留空，避开抖音 UI。
  * 主标 <= 6 字，卖点不超过 3 行。
"""
import argparse
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

W, H = 1080, 1920
BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
REG = r"C:\Windows\Fonts\msyh.ttc"
GOLD = (198, 158, 92, 255)
WHITE = (245, 245, 247, 255)
GREY = (152, 152, 158, 255)
DIM = (110, 110, 116, 255)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="")
    ap.add_argument("--title", required=True)
    ap.add_argument("--sub", default="")
    ap.add_argument("--caption", default="")
    ap.add_argument("--cta", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f_big = ImageFont.truetype(BOLD, 96)
    f_sub = ImageFont.truetype(REG, 46)
    f_tag = ImageFont.truetype(BOLD, 34)
    f_cap = ImageFont.truetype(REG, 34)
    f_cta = ImageFont.truetype(BOLD, 38)

    def center(text, font, y, fill):
        b = d.textbbox((0, 0), text, font=font)
        d.text(((W - (b[2] - b[0])) / 2 - b[0], y), text, font=font, fill=fill)

    d.line([(300, 1150), (780, 1150)], fill=(198, 158, 92, 190), width=3)
    y = 1200
    if a.tag:
        center(" ".join(a.tag), f_tag, y, GOLD)
        y += 58
    center(a.title, f_big, y, WHITE)
    y += 134
    if a.sub:
        center(a.sub, f_sub, y, GREY)
        y += 100
    if a.caption:
        center(f"「{a.caption}」", f_cap, y, DIM)
        y += 108
    if a.cta:
        d.rounded_rectangle([(W / 2 - 238, y), (W / 2 + 238, y + 92)], radius=46,
                           outline=(198, 158, 92, 210), width=2)
        center(a.cta, f_cta, y + 22, GOLD)

    img.save(a.out)
    print("saved", a.out, img.size)


if __name__ == "__main__":
    sys.exit(main())
