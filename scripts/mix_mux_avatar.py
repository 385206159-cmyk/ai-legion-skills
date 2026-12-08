import os, json, subprocess
BASE = r"F:\cc\products\_dsh_home\out\screen"
FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"
VO = os.path.join(BASE, "vo")
m = json.load(open(os.path.join(BASE, "cuts_v5.json")))
cuts, total = [c for c in m["cuts"] if c > 0], m["total"]

whoosh = os.path.join(BASE, "whoosh_v5.wav")
subprocess.run([FF, "-y", "-f", "lavfi", "-i", "anoisesrc=color=white:d=0.5:r=48000",
                "-af", "highpass=420,lowpass=7000,afade=t=in:st=0:d=0.07,afade=t=out:st=0.18:d=0.3,volume=0.42",
                whoosh], check=True, capture_output=True)
imp = os.path.join(BASE, "imp_v5.wav")
subprocess.run([FF, "-y", "-f", "lavfi", "-i", "aevalsrc=0.5*sin(2*PI*58*t)*exp(-9*t):d=0.7:s=48000",
                "-af", "lowpass=220,volume=0.5", imp], check=True, capture_output=True)

inputs = ["-i", os.path.join(BASE, "vo_v5.wav")]
widx = []
for c in cuts:
    inputs += ["-i", whoosh]
    widx.append(len(inputs) // 2 - 1)
inputs += ["-i", imp]
iidx = len(inputs) // 2 - 1

mix, labs = ["[0:a]volume=1.0[v0]"], ["[v0]"]
for k, (c, wi) in enumerate(zip(cuts, widx)):
    ms = int(c * 1000)
    mix.append(f"[{wi}:a]volume=0.24,adelay={ms}|{ms}[w{k}]")
    labs.append(f"[w{k}]")
mix.append(f"[{iidx}:a]volume=0.55,adelay=0|0[im]")
labs.append("[im]")
mix.append("".join(labs) + f"amix=inputs={len(labs)}:duration=first:dropout_transition=0,"
           "loudnorm=I=-15:TP=-1.2:LRA=9[out]")

master = os.path.join(BASE, "master_v5.wav")
subprocess.run([FF, "-y"] + inputs + ["-filter_complex", ";".join(mix), "-map", "[out]", "-t", str(total),
                "-ar", "48000", "-ac", "2", master], check=True, capture_output=True)
print("master", float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                      master], capture_output=True, text=True).stdout.strip()))

out = os.path.join(BASE, "V5_数字人讲解_官网交付.mp4")
subprocess.run([FF, "-y", "-framerate", "30", "-i", os.path.join(BASE, "video_frames_v5", "%05d.jpg"),
                "-i", master, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", out], check=True, capture_output=True)
print("done", out)
