# -*- coding: utf-8 -*-
"""lag9：只取唇部 ROI，1–6Hz 带通后搜 LAG"""
import numpy as np, subprocess, json, wave
FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
ROI = (0.45, 0.495, 0.585, 0.575)

def lip_signal(mp4):
    raw = subprocess.run([FF,"-v","error","-i",mp4,"-vf","scale=768:768","-pix_fmt","gray","-f","rawvideo","-"],
                         capture_output=True).stdout
    n = len(raw)//(768*768)
    x0,y0,x1,y1 = int(ROI[0]*768),int(ROI[1]*768),int(ROI[2]*768),int(ROI[3]*768)
    s=[]
    for i in range(n):
        f=np.frombuffer(raw[i*768*768:(i+1)*768*768],np.uint8).reshape(768,768)
        r=f[y0:y1,x0:x1].astype(np.float32)
        # 开口度：暗腔占比 + 亮齿占比之差，开口时暗增亮增
        dark=(r < np.percentile(r,20)).mean()
        s.append(dark)
    s=np.array(s); return s-s.mean()

def bp(x, fs, lo=1.0, hi=6.0):
    n=len(x); X=np.fft.rfft(x); fr=np.fft.rfftfreq(n,1/fs)
    X[(fr<lo)|(fr>hi)]=0
    return np.fft.irfft(X,n)

durs=json.load(open("work2/durs.json"))
ST=[0.68,3.45,7.32,11.90,15.56,17.73]; EN=ST[1:]+[21.83]
tl=[(s+0.45,e+0.45) for s,e in zip(ST,EN)]
hook=lip_signal("work2/dh_hook6.mp4"); end=lip_signal("work2/dh_end6.mp4")
with wave.open("work/voice.wav") as w:
    sr=w.getframerate(); ch=w.getnchannels()
    d=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
if ch==2: d=d.reshape(-1,2).mean(1)
hop=sr//100
e=np.array([np.sqrt((d[i*hop:(i+1)*hop]**2).mean()) for i in range(len(d)//hop)])
e=bp(e,100)
T=len(e)/100.0

def corr(clip,seg,lag):
    t0=tl[seg][0]; t1=min(tl[seg][1],T); ts=np.arange(t0,t1,0.01)
    v=[]
    for t in ts:
        fi=int((t-t0)*25)-lag
        v.append(clip[fi] if 0<=fi<len(clip) else 0.0)
    v=np.array(v); ev=e[int(t0*100):int(t0*100)+len(v)]
    if v.std()<1e-9 or ev.std()<1e-9: return 0.0
    v=(v-v.mean())/v.std(); ev=(ev-ev.mean())/ev.std()
    return float((v*ev).mean())

for name,clip,seg in (("hook",hook,0),("end",end,5)):
    cs={lag:corr(clip,seg,lag) for lag in range(-30,11)}
    best=max(cs,key=cs.get)
    print(name,"best LAG",best,"corr",round(cs[best],3),"| 邻居",{k:round(cs[k],2) for k in (best-4,best-2,best,best+2,best+4) if k in cs})
