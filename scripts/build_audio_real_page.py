import os, json, subprocess
BASE = r"F:\cc\products\_dsh_home\out\screen"
VO = os.path.join(BASE, "vo")
FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"
GAP = 0.30

meta = json.load(open(os.path.join(VO, "meta.json"), encoding="utf8"))
gap = os.path.join(VO, "gap.wav")
subprocess.run([FF, "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(GAP), gap],
               check=True, capture_output=True)

seq = []
for i, m in enumerate(meta, 1):
    w = os.path.join(VO, f"l{i}.wav")
    subprocess.run([FF, "-y", "-i", m["file"], "-ar", "48000", "-ac", "1", w], check=True, capture_output=True)
    if i > 1:
        seq.append(gap)
    seq.append(w)

inputs, order = [], []
for i, f in enumerate(seq):
    inputs += ["-i", f]
    order.append(f"[{i}:a]")
fc = "".join(order) + f"concat=n={len(seq)}:v=0:a=1[out]"
out = os.path.join(VO, "vo_raw.wav")
subprocess.run([FF, "-y"] + inputs + ["-filter_complex", fc, "-map", "[out]", out], check=True, capture_output=True)
d = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                    "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
print("vo_raw", d)
