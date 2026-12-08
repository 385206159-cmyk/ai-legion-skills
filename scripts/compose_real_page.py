import os, json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = r"F:\cc\products\_dsh_home\out\screen"
FR = os.path.join(BASE, "frames")
VO = os.path.join(BASE, "vo")
W, H = 1080, 1920
FPS = 30
GAP = 0.30
F_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
F_REG = r"C:\Windows\Fonts\msyh.ttc"

meta = json.load(open(os.path.join(VO, "meta.json"), encoding="utf8"))
for m in meta:
    m["dur"] = float(m["dur"])

SHOTS = {"A": 165, "B": 180, "C": 210, "D": 165}
TRIM = {"A": (0, 40, 1440, 880), "B": (0, 130, 1440, 750), "C": (0, 20, 1440, 880)}

PLAN = [
 dict(shot="A", mode="full", s0=1.00, s1=1.02, cy=700),
 dict(shot="A", mode="full", s0=1.00, s1=1.02, cy=700),
 dict(shot="A", mode="full", s0=1.01, s1=1.03, cy=700),
 dict(shot="A", mode="crop", box=(818, 290, 1272, 606), s0=1.00, s1=1.02, cy=700),
 dict(shot="A", mode="crop", box=(818, 290, 1272, 606), s0=1.00, s1=1.02, cy=700),
 dict(shot="B", mode="full", s0=1.00, s1=1.03, cy=700),
 dict(shot="C", mode="full", s0=1.00, s1=1.03, cy=700),
 dict(shot="D", mode="full", s0=1.00, s1=1.02, cy=800),
 dict(shot="D", mode="full", s0=1.01, s1=1.04, cy=810),
]

TAGS = ["01 · 交付物", "02 · 第一屏", "03 · 数字", "04 · 出厂记录", "05 · 采购视角",
        "06 · 三张卡", "07 · 工艺链", "08 · 手机端", "09 · 收口"]

f_tag = ImageFont.truetype(F_BOLD, 27)
f_cap = ImageFont.truetype(F_BOLD, 52)

TOTAL_FRAMES = 1


def load(shot, i):
    return Image.open(os.path.join(FR, shot, f"{i:04d}.jpg")).convert("RGB")


def frame_at(shot, n, p):
    k = p * (n - 1)
    if k > n - 1:
        k = 2 * (n - 1) - k
    k = max(0, min(n - 1, k))
    return load(shot, int(round(k)))


def rrect_mask(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=r, fill=255)
    return m


def split_caption(txt, draw, font, maxw):
    """按标点优先断行，避免把词从中间劈开"""
    parts, cur = [], ""
    for ch in txt:
        cur += ch
        if ch in "，。：；、？！":
            parts.append(cur); cur = ""
    if cur:
        parts.append(cur)
    lines, line = [], ""
    for seg in parts:
        if draw.textlength(line + seg, font=font) <= maxw:
            line += seg
        else:
            if line:
                lines.append(line)
            line = seg if draw.textlength(seg, font=font) <= maxw else ""
            if not line:
                # 超长片段硬切
                for ch in seg:
                    if draw.textlength(line + ch, font=font) > maxw:
                        lines.append(line); line = ch
                    else:
                        line += ch
    if line:
        lines.append(line)
    return lines


def compose_frame(idx, local_t, dur, plan, tag, caption):
    shot = plan["shot"]
    p = local_t / max(1e-6, dur)
    img = load(shot, 0) if plan["mode"] == "crop" else frame_at(shot, SHOTS[shot], p)
    if plan["mode"] != "crop" and shot in TRIM:
        img = img.crop(TRIM[shot])

    bg = img.resize((150, max(1, int(img.height * 150 / img.width))), Image.BICUBIC)
    bg = bg.filter(ImageFilter.GaussianBlur(8))
    bw, bh = W, int(bg.height * W / bg.width)
    if bh < H:
        bw, bh = int(bg.width * H / bg.height), H
    bg = bg.resize((bw, bh), Image.LANCZOS)
    canvas = bg.crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
    canvas = Image.eval(canvas, lambda v: int(v * 0.55))
    canvas = Image.blend(canvas, Image.new("RGB", (W, H), (8, 10, 14)), 0.42)

    s = plan["s0"] + (plan["s1"] - plan["s0"]) * p
    if local_t < 0.30:
        s *= 1.0 + 0.03 * (1 - local_t / 0.30)
    hand = math.sin(local_t * 1.6) * 3

    if plan["mode"] == "crop":
        card = img.crop(plan["box"])
        cw0 = 940
    else:
        card = img
        cw0 = 1040 if shot != "D" else 660
    cw, ch = int(cw0 * s), int(card.height * cw0 * s / card.width)
    card = card.resize((cw, ch), Image.LANCZOS)
    cx, cy = W // 2, plan["cy"] + hand
    x, y = int(cx - cw / 2), int(cy - ch / 2)

    canvas = canvas.convert("RGBA")
    sh = Image.new("RGBA", (cw + 180, ch + 180), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", (cw, ch), (0, 0, 0, 175)), (90, 90), rrect_mask((cw, ch), 26))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(36)), (x - 90, y - 62))

    c2 = card.convert("RGBA")
    c2.putalpha(rrect_mask((cw, ch), 26))
    canvas.alpha_composite(c2, (x, y))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([x, y, x + cw - 1, y + ch - 1], radius=26, outline=(255, 255, 255, 50), width=1)

    if shot == "D":
        grad = Image.new("RGBA", (cw, 160), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        for i in range(160):
            gd.line([(0, i), (cw, i)], fill=(0, 0, 0, int(238 * (i / 159) ** 1.4)))
        canvas.alpha_composite(grad, (x, y + ch - 160))

    d.ellipse([70, 96, 84, 110], fill=(200, 164, 98, 255))
    d.text((100, 84), tag, font=f_tag, fill=(236, 238, 242, 255))
    d.line([70, 138, 114, 138], fill=(200, 164, 98, 200), width=2)

    if caption:
        lines = split_caption(caption, d, f_cap, W - 150)[:3]
        cap_p = min(1.0, local_t / 0.30)
        dy = int((1 - cap_p) * 14)
        yy = (1600 if shot == "D" else 1420) + dy
        for ln in lines:
            tw = d.textlength(ln, font=f_cap)
            d.text(((W - tw) / 2, yy), ln, font=f_cap, fill=(255, 255, 255, int(255 * cap_p)),
                   stroke_width=3, stroke_fill=(0, 0, 0, int(200 * cap_p)))
            yy += 74

    prog = min(1.0, (idx + 1) / TOTAL_FRAMES)
    d.line([0, H - 9, int(W * prog), H - 9], fill=(200, 164, 98, 150), width=4)
    return canvas.convert("RGB")


t = 0.0
segs = []
for m, pl in zip(meta, PLAN):
    segs.append((t, t + m["dur"], pl, m))
    t += m["dur"] + GAP
TOTAL = t
TOTAL_FRAMES = int(TOTAL * FPS)

outdir = os.path.join(BASE, "video_frames")
os.makedirs(outdir, exist_ok=True)
ONLY = None
if "--only" in sys.argv:
    ONLY = int(sys.argv[sys.argv.index("--only")+1])
if ONLY is None:
    for f in os.listdir(outdir):
        os.remove(os.path.join(outdir, f))

idx = 0
for k, (st, en, pl, m) in enumerate(segs):
    dur = en - st
    if ONLY is not None and k != ONLY:
        idx += int(round(dur * FPS)); continue
    for j in range(int(round(dur * FPS))):
        compose_frame(idx, j / FPS, dur, pl, TAGS[k], m["text"]).save(
            os.path.join(outdir, f"{idx:05d}.jpg"), quality=90)
        idx += 1
print("frames", idx, "total", round(TOTAL, 2))
json.dump({"total": TOTAL, "frames": idx,
           "segs": [{"start": round(s, 2), "end": round(e, 2), "shot": p["shot"]} for s, e, p, _ in segs]},
          open(os.path.join(BASE, "timeline.json"), "w"), indent=1)









