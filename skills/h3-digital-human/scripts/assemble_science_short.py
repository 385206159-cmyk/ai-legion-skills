# -*- coding: utf-8 -*-
"""《698》科普版 v4：信息卡与出镜镜交替，画外音与图形逐块对齐，19.9s。"""
import glob, os, subprocess
import numpy as np

FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"
B = r"F:\cc\products\_dsh_home\out\duanju_s1\film"
VO2 = os.path.join(B, "vo2")
SR = 48000

SEGS = [
    ("cards/c0", None, 0.0),
    ("cards/ca", os.path.join(VO2, "chen_p1_fin.wav"), 0.30),
    ("cards/cb", os.path.join(VO2, "chen_p2_fin.wav"), 0.35),
    ("comp_p3_v4", os.path.join(VO2, "chen_p3_fin.wav"), 0.30),
    ("comp_p4_v4", os.path.join(VO2, "chen_p4_fin.wav"), 0.30),
    ("comp_p6_v4", os.path.join(VO2, "chen_p6_fin.wav"), 0.30),
    ("cards/cend", os.path.join(VO2, "chen_p5_fin.wav"), 0.40),
]


def dur(p):
    return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())


def load_wav(p):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-ar", str(SR), "-ac", "1",
                          "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def main():
    parts, marks, total = [], [], 0.0
    for name, wav, extra in SEGS:
        d = os.path.join(B, name)
        n = len(glob.glob(os.path.join(d, "*.png")))
        keep = min(n, int(round((dur(wav) + extra) * 24))) if wav else n
        out = os.path.join(B, name.replace("/", "_") + "_v4.mp4")
        subprocess.run([FF, "-y", "-v", "error", "-framerate", "24", "-i",
                        os.path.join(d, "f_%04d.png"), "-frames:v", str(keep),
                        "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                        "-pix_fmt", "yuv420p", out], check=True)
        parts.append(out)
        marks.append((total, keep / 24.0, wav))
        total += keep / 24.0
        print("%-12s %5.2fs (%d/%d)" % (name, keep / 24.0, keep, n))
    print("TOTAL %.2fs" % total)

    master = np.zeros(int((total + 0.2) * SR), np.float32)
    for t, _d, wav in marks:
        if wav and os.path.exists(wav):
            a = load_wav(wav)
            s = int(t * SR)
            e = min(len(master), s + len(a))
            master[s:e] += a[:e - s]
    peak = np.abs(master).max() or 1.0
    master = master / peak * 0.82
    import soundfile as sf
    wav_out = os.path.join(B, "master_v4.wav")
    sf.write(wav_out, master, SR)

    lst = os.path.join(B, "concat_v4.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for p in parts:
            f.write("file '%s'\n" % p.replace("\\", "/"))
    joined = os.path.join(B, "joined_v4.mp4")
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", joined], check=True)
    final = os.path.join(B, "698_科普版_v4.mp4")
    subprocess.run([FF, "-y", "-v", "error", "-i", joined, "-i", wav_out,
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
    print("FINAL", final)


if __name__ == "__main__":
    main()

