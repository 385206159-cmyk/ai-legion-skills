import os, json, subprocess
BASE = r"F:\cc\products\_dsh_home\out\screen"
VO = os.path.join(BASE, "vo")
VO2 = os.path.join(BASE, "vo_open")
FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"
GAP = 0.30

srcs = [os.path.join(VO2, "o1.wav"), os.path.join(VO2, "o2.wav")] + \
       [os.path.join(VO, f"l{i}.wav") for i in range(2, 10)]

gap = os.path.join(BASE, "gap_v5.wav")
subprocess.run([FF, "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(GAP), gap],
               check=True, capture_output=True)

seq, cuts, t = [], [], 0.0
for i, s in enumerate(srcs):
    ar = os.path.join(BASE, f"_v5_{i}.wav")
    subprocess.run([FF, "-y", "-i", s, "-ar", "48000", "-ac", "1", ar], check=True, capture_output=True)
    d = float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ar],
                             capture_output=True, text=True).stdout.strip())
    if i > 0:
        seq.append(gap)
    cuts.append(round(t, 3))
    seq.append(ar)
    t += d + GAP

inputs, order = [], []
for i, f in enumerate(seq):
    inputs += ["-i", f]
    order.append(f"[{i}:a]")
fc = "".join(order) + f"concat=n={len(seq)}:v=0:a=1[out]"
out = os.path.join(BASE, "vo_v5.wav")
subprocess.run([FF, "-y"] + inputs + ["-filter_complex", fc, "-map", "[out]", out], check=True, capture_output=True)
d = float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                         capture_output=True, text=True).stdout.strip())
json.dump({"cuts": cuts, "total": round(d, 3)}, open(os.path.join(BASE, "cuts_v5.json"), "w"), indent=1)
print("vo_v5", d, "cuts", cuts)
