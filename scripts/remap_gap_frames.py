import os, json, shutil
BASE = r"F:\cc\products\_dsh_home\out\screen"
SRC = os.path.join(BASE, "video_frames")
DST = os.path.join(BASE, "video_frames2")
GAP_FRAMES = 9

meta = json.load(open(os.path.join(BASE, "vo", "meta.json"), encoding="utf8"))
counts = [int(round(float(m["dur"]) * 30)) for m in meta]
assert sum(counts) == len(os.listdir(SRC)), (sum(counts), len(os.listdir(SRC)))

if os.path.isdir(DST):
    shutil.rmtree(DST)
os.makedirs(DST)

src_idx = 0
out_idx = 0
for k, c in enumerate(counts):
    for j in range(c):
        shutil.copyfile(os.path.join(SRC, f"{src_idx:05d}.jpg"), os.path.join(DST, f"{out_idx:05d}.jpg"))
        src_idx += 1
        out_idx += 1
    if k < len(counts) - 1:
        last = os.path.join(SRC, f"{src_idx-1:05d}.jpg")
        for _ in range(GAP_FRAMES):
            shutil.copyfile(last, os.path.join(DST, f"{out_idx:05d}.jpg"))
            out_idx += 1
print("frames", out_idx, "seconds", round(out_idx / 30, 2))
