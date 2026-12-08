# -*- coding: utf-8 -*-
"""《698》整片拼装 v2：按"台词说完就切"剪掉每镜尾巴的死气，空镜压到 1.2s 做节奏点。"""
import glob, os, subprocess
import numpy as np

FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"
B = r"F:\cc\products\_dsh_home\out\duanju_s1\film"
VO = os.path.join(B, "vo2")
VO1 = os.path.join(B, "vo")
SR = 48000

# (段目录, 配音, 台词说完后的留白秒数 / 空镜固定秒数)
SEGS = [
    ("comp_s1", os.path.join(VO1, "client_s1_fin.wav"), 0.80),
    ("comp_p1", os.path.join(VO, "chen_p1_fin.wav"), 0.30),
    ("comp_s3", None, 1.20),
    ("comp_p2", os.path.join(VO, "chen_p2_fin.wav"), 0.30),
    ("comp_p3", os.path.join(VO, "chen_p3_fin.wav"), 0.30),
    ("comp_s5", None, 1.20),
    ("comp_p4", os.path.join(VO, "chen_p4_fin.wav"), 0.30),
    ("comp_s7", None, 1.20),
    ("comp_p5", os.path.join(VO, "chen_p5_fin.wav"), 0.30),
    ("comp_p6", os.path.join(VO, "chen_p6_fin.wav"), 0.30),
    ("card", None, 1.50),
]


def dur(p):
    return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())


def load_wav(p):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-ar", str(SR), "-ac", "1",
                          "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def main():
    plan = []
    for name, wav, extra in SEGS:
        n = len(glob.glob(os.path.join(B, name, "*.png")))
        want = (dur(wav) + extra) if wav else extra
        keep = max(8, min(n, int(round(want * 24))))
        plan.append([name, wav, keep, n])

    parts, total, marks = [], 0.0, []
    for name, wav, keep, n in plan:
        out = os.path.join(B, name + "_t.mp4")
        subprocess.run([FF, "-y", "-v", "error", "-framerate", "24",
                        "-i", os.path.join(B, name, "f_%04d.png"),
                        "-frames:v", str(keep),
                        "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                        "-pix_fmt", "yuv420p", out], check=True)
        parts.append(out)
        d = keep / 24.0
        marks.append((total, d, wav))
        total += d
        print("%-9s %5.2fs (%d/%d)" % (name, d, keep, n))
    print("TOTAL %.2fs" % total)

    master = np.zeros(int((total + 0.2) * SR), np.float32)
    for t, d, wav in marks:
        if wav and os.path.exists(wav):
            a = load_wav(wav)
            s = int(t * SR)
            e = min(len(master), s + len(a))
            master[s:e] += a[:e - s]
    peak = np.abs(master).max() or 1.0
    master = master / peak * 0.82
    import soundfile as sf
    wav_out = os.path.join(B, "master2.wav")
    sf.write(wav_out, master, SR)

    lst = os.path.join(B, "concat2.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for p in parts:
            f.write("file '%s'\n" % p.replace("\\", "/"))
    joined = os.path.join(B, "joined2.mp4")
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", joined], check=True)
    final = os.path.join(B, "698_整片_v2.mp4")
    subprocess.run([FF, "-y", "-v", "error", "-i", joined, "-i", wav_out,
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
    print("FINAL", final)


if __name__ == "__main__":
    main()
