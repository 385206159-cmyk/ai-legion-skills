# -*- coding: utf-8 -*-
import numpy as np, wave, json, subprocess, os
FF=r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
src="work/voice.wav"; tmp="work/v16.wav"
subprocess.run([FF,"-y","-v","error","-i",src,"-ac","1","-ar","16000",tmp],check=True)
with wave.open(tmp) as w:
    sr=w.getframerate(); d=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
bed_len=94/25.0
out={}
for name,(a,b) in {"hook":(1.10,3.20),"end":(18.86,22.18)}.items():
    s=d[int(a*sr):int(b*sr)]
    need=int(bed_len*sr)-len(s)
    if need<0:
        s=s[:int(bed_len*sr)]; need=0
    bed=np.concatenate([s,np.zeros(need,np.float32)])
    p=f"work2/bed_{name}.wav"
    with wave.open(p,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(bed,-1,1)*32767).astype(np.int16).tobytes())
    out[name]={"path":os.path.abspath(p),"len":round(len(bed)/sr,3),"speech":[a,b]}
print(json.dumps(out,ensure_ascii=False,indent=1))
