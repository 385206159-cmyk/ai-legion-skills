# -*- coding: utf-8 -*-
"""
gen7_dh.py —— 在 gen6 版式上补齐"细节层"：
1) 60fps（原 25fps 的动作在 60fps 下才顺）
2) 逐帧胶片颗粒（只加纹理、不动版式，所以不会抖）
3) 弹性入场（easeOutBack 轻微回弹）
4) 程序化动作音效（sfxlib：点击/滑入/盖章/撕带/荧光笔/报错/成功）
用法：python gen7_dh.py <hook.mp4> <end.mp4>
"""
import os, sys, json, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gen6_dh as g
import sfxlib
import fxkit

g.FPS = 60
SRC_FPS = 24      # H3 原件 24fps，1:1 取帧


def ease_back(p):
    p = max(0.0, min(1.0, p))
    s = 1.42
    q = p - 1
    return 1 + (s + 1) * q ** 3 + s * q ** 2


g.ease = ease_back

_rng = np.random.default_rng(7)
GRAIN = _rng.normal(0, 1.5, (1080, 1920, 1)).astype(np.float32)


def add_grain(img, i):
    a = np.asarray(img).astype(np.float32)
    k = 1 + (i % 3)
    a += GRAIN * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


_FX = {}


def probe_frames(mp4):
    try:
        out = g.sh(f'"{g.FP}" -v error -select_streams v:0 -count_frames '
                   f'-show_entries stream=nb_read_frames -of csv=p=0 "{mp4}"')
        return int(out.strip().splitlines()[0])
    except Exception:
        return 90


def flat_gain(frames, strength=0.75):
    """2D 平场校正：从整段平均帧的低频亮度里算一次增益图，整段共用。
    专治 H3 输出里那种"竖带 / 矩形块"的曝光台阶，同时不动高频细节和五官边缘。"""
    acc = np.zeros((768, 768), np.float32)
    for f in frames:
        acc += np.asarray(f.convert("L"), np.float32)
    mean = acc / max(1, len(frames))
    small = Image.fromarray(mean.astype(np.uint8)).resize((96, 96), Image.BILINEAR)
    small = small.filter(ImageFilter.GaussianBlur(5))
    sm = np.asarray(small.resize((768, 768), Image.BICUBIC), np.float32)
    tgt = np.median(sm[300:470, 250:520])
    gn = np.clip(tgt / np.maximum(sm, 1.0), 0.90, 1.12)
    return (gn - 1.0) * strength + 1.0


def apply_gain(frames, gain):
    out = []
    for f in frames:
        a = np.asarray(f).astype(np.float32)
        out.append(Image.fromarray(np.clip(a * gain[:, :, None], 0, 255).astype(np.uint8)))
    return out


def fx_layer(mode):
    """页面家具层：每场只生成一次，之后按 alpha 合成"""
    if mode not in _FX:
        lay = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
        _FX[mode] = fxkit.decorate(lay, mode)
    return _FX[mode]


def write_wav(path, stereo):
    d = np.clip(stereo, -1, 1)
    pcm = (d * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sfxlib.SR)
        w.writeframes(pcm.tobytes())


def event_table(tl, durs):
    """按各场元素的入场时刻排音效（与 gen6 的 p 曲线一致：p=(t-start)/(dur*0.62)）"""
    ev = []
    for k, ((s, e), d) in enumerate(zip(tl, durs)):
        q = lambda x, s=s, d=d: s + x * d * 0.62

        def add(t, name, gain=1.0, pan=0.0):
            ev.append((round(t, 3), name, gain, pan))

        if k == 0:      # hook：一句砸下 + 三行清单 + 荧光笔
            add(s, "hit", 0.9); add(s + 0.06, "slide", 0.7)
            add(q(0.02), "tick", 0.5, -0.2); add(q(0.14), "tick", 0.5, 0.1)
            add(q(0.42), "squeak", 0.8, -0.1)
            for i in range(3):
                add(q(0.45 + i * 0.14), "tick", 0.45, 0.2)
        elif k == 1:    # oom：终端卡滑入 + 打字 + 报错 + 两条纸带
            add(q(0.18), "whoosh", 0.7); add(q(0.26), "tick", 0.4, -0.3)
            add(q(0.34), "tick", 0.4, 0.3); add(q(0.46), "buzz", 0.75)
            add(q(0.55), "slide", 0.8, -0.2); add(q(0.70), "slide", 0.7, 0.2)
            add(q(0.86), "tick", 0.4)
        elif k == 2:    # ver：纸表贴上 + 两行 + 红笔 + 盖章
            add(q(0.15), "slide", 0.85); add(q(0.26), "tick", 0.4, -0.2)
            add(q(0.34), "tick", 0.4, 0.2); add(q(0.42), "pen", 0.7)
            add(q(0.50), "stamp", 0.95, 0.15); add(q(0.72), "whoosh", 0.5, 0.2)
        elif k == 3:    # quant：数字滚动 + 斜线填充 + 红标签撕贴
            add(q(0.20), "roll", 0.8); add(q(0.55), "whoosh", 0.55, -0.1)
            add(q(0.62), "peel", 0.8, 0.1)
        elif k == 4:    # ok：终端打字 + 成功钟
            add(s, "tick", 0.4, -0.2); add(s + 0.10, "tick", 0.4, 0.2)
            add(s + 0.22, "chime", 0.9)
            add(q(0.76) if q(0.76) < s + d else s + d - 0.1, "chime", 0.6)
        else:           # end：便签滑入 + 荧光笔
            add(q(0.14), "slide", 0.8, 0.2); add(q(0.40), "squeak", 0.8, 0.1)
            add(q(0.05), "hit", 0.7)
    return ev


def main():
    hook_mp4 = sys.argv[1] if len(sys.argv) > 1 else ""
    end_mp4 = sys.argv[2] if len(sys.argv) > 2 else ""
    g.LAG.clear()
    lg = os.path.join(g.WORK2, "lag.json")
    if os.path.exists(lg):
        g.LAG.update(json.load(open(lg, encoding="utf-8")))
    durs0 = json.load(open(os.path.join(g.WORK2, "durs.json")))
    total_a = g.build_audio(durs0)
    # 场景起点一律取"实测语音起点"（work2/st.json），不再硬编码，
    # 这样字幕/卡片与人声同起，口型补偿也归零
    sp = os.path.join(g.WORK2, "st.json")
    if os.path.exists(sp):
        sj = json.load(open(sp, encoding="utf-8"))
        ST = list(sj["onsets"])
    else:
        ST = [s + 0.45 for s in [0.68, 3.45, 7.32, 11.90, 15.56, 17.73]]
    EN = ST[1:] + [total_a]
    tl = list(zip(ST, EN))
    durs = [e - s for s, e in tl]
    print("· 场景起点", [round(x, 2) for x in ST])
    total = max(total_a, tl[-1][1] + 0.7)
    print("· 时长", round(total, 2), "· fps", g.FPS)

    nf_h = probe_frames(hook_mp4)
    nf_e = probe_frames(end_mp4)
    hook_frames = g.extract_frames(hook_mp4, nf_h)   # 1:1，不再拉伸
    end_frames = g.extract_frames(end_mp4, nf_e)
    if hook_frames:
        hook_frames = apply_gain(hook_frames, flat_gain(hook_frames))
    if end_frames:
        end_frames = apply_gain(end_frames, flat_gain(end_frames))
    print("· 人像后处理完成", nf_h, nf_e)

    ev = event_table(tl, durs)
    write_wav(os.path.join(g.WORK, "sfx.wav"), sfxlib.render_events(ev, total))
    print("· 音效事件", len(ev))

    # 人声后期：去浑浊 / 提清晰度 / 压齿音 / 轻压缩 / 室内短混响（削掉 TTS 的"平直感"）
    g.sh(f'"{g.FF}" -y -i "{g.WORK}/voice.wav" -af '
         f'"highpass=f=92,equalizer=f=285:t=q:w=1.2:g=-2.2,equalizer=f=3000:t=q:w=1.4:g=1.8,'
         f'equalizer=f=7800:t=q:w=1.6:g=-3.5,acompressor=threshold=-18dB:ratio=2.6:attack=6:release=170,'
         f'aecho=0.82:0.58:13|31|57:0.10|0.055|0.026,alimiter=limit=0.95" '
         f'-ar 48000 -ac 2 "{g.WORK}/voice_proc.wav" -loglevel error')
    print("· 人声后期完成")

    n = int(total * g.FPS)
    fdir = os.path.join(g.WORK, "frames")
    os.makedirs(fdir, exist_ok=True)
    for f in os.listdir(fdir):
        os.remove(os.path.join(fdir, f))
    for i in range(n):
        t = i / g.FPS
        seg = 0
        for k, (s, e) in enumerate(tl):
            if t >= s:
                seg = k
        mode = g.LINES[seg][2]
        img = g.base_canvas()
        d = ImageDraw.Draw(img, "RGBA")
        p = min(1.0, (t - tl[seg][0]) / max(0.4, durs[seg] * 0.62))
        dh = None
        if mode == "hook" and hook_frames:
            fi = int((t - tl[seg][0]) * SRC_FPS) - g.LAG.get("hook", 0)
            dh = hook_frames[max(0, min(len(hook_frames) - 1, fi))]
        elif mode == "end" and end_frames:
            fi = int((t - tl[seg][0]) * SRC_FPS) - g.LAG.get("end", 0)
            dh = end_frames[max(0, min(len(end_frames) - 1, fi))]
        g.SCENES[mode](img, d, t, p, dh)
        # 页面家具（手写旁注/回形针/咖啡渍/笔）：动作过半才浮上来
        gate = min(1.0, max(0.0, (p - 0.45) / 0.25))
        if gate > 0 and mode != "ok":
            fx = fx_layer(mode)
            if gate < 1.0:
                fx = fx.copy()
                fx.putalpha(fx.getchannel("A").point(lambda v: int(v * gate)))
            img.paste(fx, (0, 0), fx)
        d = ImageDraw.Draw(img, "RGBA")
        txt = g.LINES[seg][0].rstrip("。")
        fsub = g.F(g.F_BOLD, 44)
        bb = d.textbbox((0, 0), txt, font=fsub)
        tw = bb[2] - bb[0]
        bx = (g.W - tw) // 2 - 32
        d.rounded_rectangle([bx, 846, bx + tw + 64, 940], 10, fill=(24, 24, 26, 236),
                            outline=(250, 250, 248, 46), width=1)
        d.text(((g.W - tw) // 2 - bb[0], 858), txt, font=fsub, fill=(255, 255, 255, 255))
        img = add_grain(img, i)
        img.convert("RGB").save(os.path.join(fdir, f"f{i:05d}.png"), compress_level=1)
    print("· 帧序列", n, "→ 编码")
    g.sh(f'"{g.FF}" -y -framerate {g.FPS} -i "{fdir}/f%05d.png" -c:v libx264 -preset medium -crf 18 '
         f'-pix_fmt yuv420p -r {g.FPS} "{g.WORK}/pic_dh7.mp4" -loglevel error')
    print("· 混音（人声 + 动作音效）")
    g.sh(f'"{g.FF}" -y -i "{g.WORK}/pic_dh7.mp4" -i "{g.WORK}/voice_proc.wav" -i "{g.WORK}/sfx.wav" '
         f'-filter_complex "[1:a]volume=1.0[v];[2:a]volume=0.75[s];[v][s]amix=inputs=2:duration=first:dropout_transition=0,'
         f'loudnorm=I=-14:TP=-1.5:LRA=9[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k '
         f'-movflags +faststart "{g.OUT}/AI科普001_横屏16比9_数字人版.mp4" -loglevel error')
    print(g.sh(f'"{g.FP}" -v error -show_entries stream=width,height,r_frame_rate -show_entries format=duration '
               f'-of csv=p=0 "{g.OUT}/AI科普001_横屏16比9_数字人版.mp4"'))


if __name__ == "__main__":
    main()
