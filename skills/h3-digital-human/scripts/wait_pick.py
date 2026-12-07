# -*- coding: utf-8 -*-
"""等指定 prompt_id 出片并量头动：python wait_pick.py <pi> <pid1> [pid2 ...]"""
import sys, os, json, time, subprocess, glob
import numpy as np, cv2, urllib.request

ROOT = r"F:\tmp\mt\ind\mx"
FID = "b02v2_mp_canyin"
FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
OUTD = r"F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\output\mx"
BASE = "http://127.0.0.1:8190"
LIM = 6.0

pi = int(sys.argv[1]); pids = sys.argv[2:]


def head_motion(mp4, tmp):
    os.makedirs(tmp, exist_ok=True)
    for f in glob.glob(os.path.join(tmp, "*.png")):
        os.remove(f)
    subprocess.run([FF, "-y", "-v", "error", "-i", mp4, "-vf", "fps=24",
                    os.path.join(tmp, "%04d.png")], check=True)
    fs = sorted(glob.glob(os.path.join(tmp, "*.png")))
    base = cv2.imread(fs[0], cv2.IMREAD_GRAYSCALE); h, w = base.shape
    tx0, tx1, ty0, ty1 = int(w * .30), int(w * .70), int(h * .18), int(h * .58)
    tpl = base[ty0:ty1, tx0:tx1]
    dxs, dys, sc = [], [], []
    for f in fs[1:]:
        img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
        r = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        dxs.append(loc[0] - tx0); dys.append(loc[1] - ty0); sc.append(mx)
    dxs, dys, sc = map(np.array, (dxs, dys, sc)); keep = sc > .45
    fw = tx1 - tx0
    return dict(dx=float((dxs[keep].max() - dxs[keep].min()) / fw * 100),
                dy=float((dys[keep].max() - dys[keep].min()) / fw * 100),
                jit=float(np.abs(np.diff(dxs[keep])).mean() + np.abs(np.diff(dys[keep])).mean()))


def find_out(pid):
    """从 history 里取输出文件名"""
    try:
        with urllib.request.urlopen(f"{BASE}/history/{pid}", timeout=10) as r:
            h = json.load(r)
    except Exception:
        return None
    if pid not in h:
        return None
    outs = h[pid].get("outputs", {})
    for node in outs.values():
        for v in node.values():
            if isinstance(v, list):
                for it in v:
                    if isinstance(it, dict) and it.get("filename", "").endswith(".mp4"):
                        return os.path.join(OUTD, it["filename"])
    return None


deadline = time.time() + 7200
best = None
pending = list(pids)
while pending and time.time() < deadline:
    for pid in list(pending):
        f = find_out(pid)
        if not f or not os.path.exists(f):
            continue
        m = head_motion(f, os.path.join(ROOT, FID, "chk_head_p%d" % pi))
        ok = m and m["dx"] <= LIM and m["dy"] <= LIM
        print("%s %s 横移%.1f%% 纵移%.1f%% -> %s" % (pid[:8], os.path.basename(f), m["dx"], m["dy"],
                                                    "OK" if ok else "弃"), flush=True)
        if ok:
            best = (pid, f, m); break
        pending.remove(pid)
    if best:
        break
    time.sleep(20)

if best:
    pid, f, m = best
    json.dump(dict(pi=pi, mp4=os.path.basename(f), pid=pid, **m),
              open(os.path.join(ROOT, FID, "pick_p%d.json" % pi), "w"), ensure_ascii=False)
    print("ACCEPT %s" % os.path.basename(f), flush=True)
else:
    print("NO-ACCEPT 全部不合格或超时", flush=True)
