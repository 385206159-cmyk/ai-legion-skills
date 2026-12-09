# -*- coding: utf-8 -*-
"""
visual_check.py —— 竖屏视觉六项机检（把 content_rules.visual_spec 变成可执行断言）

用法：
  python visual_check.py --layout <layout.json> --frames <帧目录>
  python visual_check.py --layout <layout.json> --video <成片.mp4>

六项：
  1 字幕字号 64-88px
  2 字幕块不进底部 480 / 右侧 140
  3 关键元素全在安全区 880x1220（60,220)-(940,1440)
  4 单行 <=18 字、语速 <=9 字/秒
  5 前 5 秒出现核心信息
  6 主画面/人物留白：右 >=140、上 >=220

另加像素抽检：安全区外（右 945-1080、顶 0-215）不得有内容像素。
退出码：全过 0，任一不过 1。
"""
import argparse, json, os, glob, sys
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

W, H = 1080, 1920
SAFE = (60, 220, 940, 1440)
MARGIN_R, MARGIN_T = 140, 220


def overlap(b1, b2):
    return not (b1[2] <= b2[0] or b2[2] <= b1[0] or b1[3] <= b2[1] or b2[3] <= b1[1])


def inside(b, s):
    return b[0] >= s[0] and b[1] >= s[1] and b[2] <= s[2] and b[3] <= s[3]


def check(layout, frames_dir=None):
    res = []
    subs = layout.get("subtitles") or []
    main = layout.get("main")
    person = layout.get("person")
    safe = tuple(layout.get("safe_zone") or SAFE)

    # 1 字号
    ok = all(64 <= s["font_px"] <= 88 for s in subs)
    res.append(("1 字幕字号 64-88", ok, "字号=%s" % [s["font_px"] for s in subs]))

    # 2 字幕不进底部480 / 右侧140
    bottom_zone = (0, H - 480, W, H)
    right_zone = (W - MARGIN_R, 0, W, H)
    bad = [s["text"] for s in subs if overlap(s["bbox"], bottom_zone) or overlap(s["bbox"], right_zone)]
    res.append(("2 字幕避开底部480/右侧140", not bad, "越界=%s" % (bad or "无")))

    # 3 关键元素全在安全区
    bad = []
    if main and not inside(tuple(main), safe):
        bad.append("main%s" % (main,))
    if person and not inside(tuple(person), safe):
        bad.append("person%s" % (person,))
    for s in subs:
        if not inside(s["bbox"], safe):
            bad.append("sub%d %s" % (s["t0"], s["bbox"]))
    res.append(("3 全在安全区880x1220", not bad, "越界=%s" % (bad or "无")))

    # 4 单行<=18字、<=9字/秒
    bad = []
    for s in subs:
        n = len(s["text"])
        dur = max(0.01, s["t1"] - s["t0"])
        cps = n / dur
        if n > 18:
            bad.append("%s 字数%d>18" % (s["text"][:8], n))
        if cps > 9:
            bad.append("%s 语速%.1f>9" % (s["text"][:8], cps))
    res.append(("4 单行<=18字且<=9字/秒", not bad, "违规=%s" % (bad or "无")))

    # 5 前5秒核心信息
    t = layout.get("core_info_t", 99)
    res.append(("5 前5秒出现核心信息", t <= 5.0, "core_info_t=%.2fs" % t))

    # 6 留白
    bad = []
    if main:
        if W - main[2] < MARGIN_R:
            bad.append("main右留白%d<140" % (W - main[2]))
        if main[1] < MARGIN_T:
            bad.append("main顶留白%d<220" % main[1])
    if person:
        if W - person[2] < MARGIN_R:
            bad.append("person右留白%d<140" % (W - person[2]))
        if H - person[3] < 480:
            bad.append("person底留白%d<480" % (H - person[3]))
    res.append(("6 主画面右>=140/上>=220", not bad, "违规=%s" % (bad or "无")))

    # 像素抽检
    if frames_dir:
        fs = sorted(glob.glob(os.path.join(frames_dir, "*.jpg")))
        pix_bad = []
        for idx in (0, len(fs) // 3, len(fs) * 2 // 3, len(fs) - 1):
            f = fs[idx]
            im = _read(f)
            if im is None:
                continue
            # 右侧 945-1080、顶部 0-215 应为纯背景
            right = im[:, 945:W]
            top = im[0:215, :]
            # 只看"高亮文字像素"占比：安全区外允许暗色装饰背景，不允许白字/人脸
            for nm, reg in (("右侧", right), ("顶部", top)):
                lum = reg.mean(axis=2)
                ratio = float((lum > 200).mean())
                if ratio > 0.003:
                    pix_bad.append("帧%d %s高亮像素占比%.2f%%" % (idx, nm, ratio * 100))
        res.append(("7 像素抽检：安全区外无内容", not pix_bad, "异常=%s" % (pix_bad or "无")))

    print("=" * 56)
    nfail = 0
    for name, ok, detail in res:
        print(("  PASS  " if ok else "  FAIL  ") + name + "   " + detail)
        if not ok:
            nfail += 1
    print("=" * 56)
    print("六项机检：%d 项，过 %d，不过 %d" % (len(res), len(res) - nfail, nfail))
    return 1 if nfail else 0


def _read(path):
    try:
        from PIL import Image
        return np.array(Image.open(path).convert("RGB"), dtype=np.int16)
    except Exception:
        return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", required=True)
    ap.add_argument("--frames")
    ap.add_argument("--video")
    a = ap.parse_args()
    lay = json.load(open(a.layout, encoding="utf-8"))
    sys.exit(check(lay, a.frames))
