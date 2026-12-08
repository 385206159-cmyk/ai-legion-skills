import os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = r"F:\cc\products\_dsh_home\out\screen"
FR = os.path.join(BASE, "frames")
VO = os.path.join(BASE, "vo")
VO2 = os.path.join(BASE, "vo_open")
W, H, FPS = 1080, 1920, 30
GAP = 0.30
F_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
F_REG = r"C:\Windows\Fonts\msyh.ttc"

# ---------- 台词与时长 ----------
LINES = [
    ("P1", "这条视频不讲价格。"),
    ("P2", "讲一个页面里到底装了什么。"),
    ("A",  "这是给一家管件厂做的首页。第一屏只干一件事：他是做什么的，做了多久。"),
    ("A",  "数字不是装饰。二十二年，三台光谱仪，正负零点零五毫米。"),
    ("A",  "右边这块，是本批出厂记录：材质、规格、光谱、打压。"),
    ("A",  "采购下单之前，最先看的就是这里，能不能对得上。"),
    ("B",  "往下滚，客户最常问的三件事，被拆成了三张卡。"),
    ("C",  "再往下是工艺链：下料、成型、检验、出厂，一件一条。"),
    ("D",  "最后一行小字：支持来图打样。"),
    ("D",  "页面不负责好看。它负责让采购在三十秒里，相信你。"),
]

def dur_of(path):
    import subprocess
    out = subprocess.run([r"C:\Tools\ffmpeg\bin\ffprobe.exe", "-v", "error", "-show_entries",
                          "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip())

AUD = []
for i, (_, _) in enumerate(LINES):
    if i == 0:
        f = os.path.join(VO2, "o1.wav")
    elif i == 1:
        f = os.path.join(VO2, "o2.wav")
    else:
        f = os.path.join(VO, f"l{i}.wav")
    AUD.append((f, dur_of(f)))

SHOTS = {"A": 165, "B": 180, "C": 210, "D": 165}
TRIM = {"A": (0, 40, 1440, 880), "B": (0, 130, 1440, 750), "C": (0, 20, 1440, 880)}
PLAN = {
 "A1": dict(shot="A", mode="full", s0=1.00, s1=1.02, cy=700),
 "A2": dict(shot="A", mode="full", s0=1.01, s1=1.03, cy=700),
 "CROP": dict(shot="A", mode="crop", box=(818, 290, 1272, 606), s0=1.00, s1=1.04, cy=700),
 "B": dict(shot="B", mode="full", s0=1.00, s1=1.03, cy=700),
 "CC": dict(shot="C", mode="full", s0=1.00, s1=1.03, cy=700),
 "D": dict(shot="D", mode="full", s0=1.00, s1=1.02, cy=800),
}
SEQ = ["P1", "P2", "A1", "A2", "CROP", "CROP", "B", "CC", "D", "D"]
TAGS = ["01 · 开讲", "02 · 正题", "03 · 第一屏", "04 · 数字", "05 · 出厂记录", "06 · 采购视角",
        "07 · 三张卡", "08 · 工艺链", "09 · 手机端", "10 · 收口"]

P_DIR = os.path.join(BASE, "presenter_hd")

f_tag = ImageFont.truetype(F_BOLD, 27)
f_cap = ImageFont.truetype(F_BOLD, 52)


def rrect_mask(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=r, fill=255)
    return m


def circle_mask(size):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, size[0] - 1, size[1] - 1], fill=255)
    return m


def load_p(sid, n, p):
    k = p * (n - 1)
    if k > n - 1:
        k = 2 * (n - 1) - k
    k = max(0, min(n - 1, k))
    return Image.open(os.path.join(P_DIR, sid, f"{int(round(k)):04d}.jpg")).convert("RGB")


def load(sid, i):
    return Image.open(os.path.join(FR, sid, f"{i:04d}.jpg")).convert("RGB")


def frame_at(sid, n, p):
    k = p * (n - 1)
    if k > n - 1:
        k = 2 * (n - 1) - k
    return load(sid, max(0, min(n - 1, int(round(k)))))


def bg_of(img):
    bg = img.resize((150, max(1, int(img.height * 150 / img.width))), Image.BICUBIC)
    bg = bg.filter(ImageFilter.GaussianBlur(8))
    bw, bh = W, int(bg.height * W / bg.width)
    if bh < H:
        bw, bh = int(bg.width * H / bg.height), H
    bg = bg.resize((bw, bh), Image.LANCZOS)
    c = bg.crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
    c = Image.eval(c, lambda v: int(v * 0.5))
    return Image.blend(c, Image.new("RGB", (W, H), (8, 10, 14)), 0.45).convert("RGBA")


def split_caption(txt, draw, font, maxw):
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
            line = ""
            for ch in seg:
                if draw.textlength(line + ch, font=font) > maxw:
                    lines.append(line); line = ch
                else:
                    line += ch
    if line:
        lines.append(line)
    return lines


def draw_tag(d, tag):
    d.ellipse([70, 96, 84, 110], fill=(200, 164, 98, 255))
    d.text((100, 84), tag, font=f_tag, fill=(236, 238, 242, 255))
    d.line([70, 138, 114, 138], fill=(200, 164, 98, 200), width=2)


def draw_caption(canvas, text, local_t, y):
    d = ImageDraw.Draw(canvas)
    lines = split_caption(text, d, f_cap, W - 150)[:3]
    a = min(1.0, local_t / 0.30)
    yy = y + int((1 - a) * 14)
    for ln in lines:
        tw = d.textlength(ln, font=f_cap)
        d.text(((W - tw) / 2, yy), ln, font=f_cap, fill=(255, 255, 255, int(255 * a)),
               stroke_width=3, stroke_fill=(0, 0, 0, int(200 * a)))
        yy += 74


def presenter_full(idx, sid, local_t, dur, tag, caption, pip_img=None):
    n = 73 if sid == "P1" else 90
    p = min(0.999, local_t / dur)
    img = load_p(sid, n, p)
    canvas = bg_of(img)
    w = int(880 * (1.0 + 0.012 * p))
    im = img.resize((w, int(w * img.height / img.width)), Image.LANCZOS)
    x, y = (W - w) // 2, 400
    m = rrect_mask(im.size, 22)
    im = im.convert("RGBA"); im.putalpha(m)
    canvas.alpha_composite(im, (x, y))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([x, y, x + w - 1, y + im.height - 1], radius=22, outline=(255, 255, 255, 55), width=1)
    draw_tag(d, tag)
    draw_caption(canvas, caption, local_t, 1450)
    return canvas


def page_frame(idx, sid, plan, local_t, dur, tag, caption, pip_img):
    p = min(0.999, local_t / dur)
    if plan["mode"] == "crop":
        img = load(sid, 0).crop(plan["box"])
    else:
        img = frame_at(sid, SHOTS[sid], p)
        if sid in TRIM:
            img = img.crop(TRIM[sid])
    canvas = bg_of(img)
    s = plan["s0"] + (plan["s1"] - plan["s0"]) * p
    if local_t < 0.30:
        s *= 1.0 + 0.03 * (1 - local_t / 0.30)
    hand = math.sin(local_t * 1.6) * 3
    if plan["mode"] == "crop":
        cw0 = 860
    elif plan["shot"] == "D":
        cw0 = 560
    else:
        cw0 = {"A": 1000, "B": 1040, "C": 1000}.get(plan["shot"], 1000)
    cw, ch = int(cw0 * s), int(img.height * cw0 * s / img.width)
    card = img.resize((cw, ch), Image.LANCZOS)
    cx = 700 if plan["shot"] == "D" else W // 2
    cy = plan["cy"] + hand
    x, y = int(cx - cw / 2), int(cy - ch / 2)

    sh = Image.new("RGBA", (cw + 180, ch + 180), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", (cw, ch), (0, 0, 0, 175)), (90, 90), rrect_mask((cw, ch), 26))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(36)), (x - 90, y - 62))

    c2 = card.convert("RGBA"); c2.putalpha(rrect_mask((cw, ch), 26))
    canvas.alpha_composite(c2, (x, y))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([x, y, x + cw - 1, y + ch - 1], radius=26, outline=(255, 255, 255, 50), width=1)

    if sid == "D":
        grad = Image.new("RGBA", (cw, 150), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        for i in range(150):
            gd.line([(0, i), (cw, i)], fill=(0, 0, 0, int(238 * (i / 149) ** 1.4)))
        canvas.alpha_composite(grad, (x, y + ch - 150))

    draw_tag(d, tag)

    # 讲解小窗：右上角圆窗
    if pip_img is not None:
        pw = 268
        px, py = (60, 690) if plan["shot"] == "D" else (790, 108)
        pim = pip_img.resize((pw, pw), Image.LANCZOS).convert("RGBA")
        pim.putalpha(circle_mask((pw, pw)))
        ring = Image.new("RGBA", (pw + 8, pw + 8), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rd.ellipse([0, 0, pw + 7, pw + 7], outline=(200, 164, 98, 150), width=3)
        canvas.alpha_composite(pim, (px, py))
        canvas.alpha_composite(ring, (px - 4, py - 4))

    draw_caption(canvas, caption, local_t, 1420)
    return canvas


def main():
    t = 0.0
    segs = []
    for (_, txt), (af, ad) in zip(LINES, AUD):
        segs.append((t, t + ad, txt, af))
        t += ad + GAP
    total = t
    tf = int(total * FPS)

    outdir = os.path.join(BASE, "video_frames_v5")
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir):
        os.remove(os.path.join(outdir, f))

    idx = 0
    for k, (st, en, txt, _) in enumerate(segs):
        sid = SEQ[k]
        dur = en - st
        nf = int(round(dur * FPS))
        for j in range(nf):
            lt = j / FPS
            if sid in ("P1", "P2"):
                img = presenter_full(idx, sid, lt, dur, TAGS[k], txt)
            else:
                plan = PLAN[sid]
                # 讲解小窗：循环 P2
                pn = 90
                pp = (lt * 1.15) % 1.0
                pip = load_p("P2", pn, pp).crop((150, 90, 930, 870))
                img = page_frame(idx, plan["shot"], plan, lt, dur, TAGS[k], txt, pip)
            d = ImageDraw.Draw(img)
            prog = min(1.0, (idx + 1) / tf)
            d.line([0, H - 9, int(W * prog), H - 9], fill=(200, 164, 98, 150), width=4)
            img.convert("RGB").save(os.path.join(outdir, f"{idx:05d}.jpg"), quality=90)
            idx += 1
        # 段间留白：冻结末帧，保证帧数与音轨等长
        if k < len(segs) - 1:
            for _ in range(int(round(GAP * FPS))):
                img.convert("RGB").save(os.path.join(outdir, f"{idx:05d}.jpg"), quality=90)
                idx += 1
        print("seg", k, sid, round(dur, 2), idx, flush=True)
    print("frames", idx)
    json.dump({"total": total, "frames": idx},
              open(os.path.join(BASE, "timeline_v5.json"), "w"), indent=1)


main()
