# -*- coding: utf-8 -*-
import numpy as np, wave, subprocess, os
from PIL import Image
FF=r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FILM=r"C:\Users\李宜晋\Doubao\chats\2026-12-10\new-chat-64\AI科普001_横屏16比9_数字人版_v9.mp4"
W=480; H=270
raw=r"work\film.raw"
subprocess.run([FF,"-y","-v","error","-i",FILM,"-vf",f"scale={W}:{H}","-pix_fmt","gray","-f","rawvideo",raw],check=True)
v=np.fromfile(raw,np.uint8).reshape(-1,H,W).astype(np.float32)
fps=60.0
print("film frames",len(v))
def mouth(t0,t1,roi=None):
    i0=int(t0*fps); i1=int(t1*fps)
    r=(slice(int(H*0.62),int(H*0.78)), slice(int(W*0.42),int(W*0.62)))  # 卡片内嘴部
    d=np.array([0.0]+[np.abs(v[i][r]-v[i-1][r]).mean() for i in range(i0+1,i1)])
    return d
for name,(t0,t1,sp) in {"hook":(1.0,3.9,(1.05,3.25)),"end":(18.8,22.6,(18.80,22.20))}.items():
    m=mouth(t0,t1)
    # 音频包络
    with wave.open("work/voice.wav") as w:
        sr=w.getframerate(); ch=w.getnchannels()
        a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if ch==2: a=a.reshape(-1,2).mean(1)
    seg=a[int(t0*sr):int(t1*sr)]
    hop=int(sr/fps)
    n=len(seg)//hop
    env=np.array([np.sqrt(np.mean(seg[i*hop:(i+1)*hop]**2)) for i in range(n)])
    L=min(len(m),len(env)); m2=m[:L]; e2=env[:L]
    m2=(m2-m2.mean())/(m2.std()+1e-9); e2=(e2-e2.mean())/(e2.std()+1e-9)
    best=None
    for lag in range(-30,31):
        if lag<0: c=np.corrcoef(m2[-lag:],e2[:L+lag])[0,1]
        elif lag>0: c=np.corrcoef(m2[:L-lag],e2[lag:])[0,1]
        else: c=np.corrcoef(m2,e2)[0,1]
        if best is None or c>best[1]: best=(lag,c)
    print(f"{name}: 最佳滞后 {best[0]/fps*1000:+.0f} ms  corr={best[1]:.2f}  窗口 {t0}-{t1}s")
