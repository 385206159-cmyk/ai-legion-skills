# -*- coding: utf-8 -*-
import numpy as np, wave, json
with wave.open("work/voice.wav") as w:
    sr=w.getframerate(); ch=w.getnchannels()
    d=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
if ch==2: d=d.reshape(-1,2).mean(1)
hop=int(0.005*sr)
n=len(d)//hop
e=np.array([np.sqrt(np.mean(d[i*hop:(i+1)*hop]**2)) for i in range(n)])
thr=e.max()*0.06
on=e>thr
# 合并：间隔 <0.20s 视为同一句
segs=[];i=0
while i<n:
    if on[i]:
        j=i
        while j<n and (on[j] or (j+40<n and on[j:j+40].any())):
            j+=1
        # 回退到最后一个 on
        k=j-1
        while k>i and not on[k]: k-=1
        segs.append((i*hop/sr,k*hop/sr)); i=j
    else: i+=1
segs=[(round(a,2),round(b,2)) for a,b in segs if b-a>0.25]
print(json.dumps(segs,ensure_ascii=False))
onsets=[s for s,_ in segs]
# 期望 6 句：合并过碎
groups=[]
for s_,e_ in segs:
    if groups and s_-groups[-1][1] < 0.55: groups[-1][1]=e_
    else: groups.append([s_,e_])
print(json.dumps({"onsets":[round(a,3) for a,b in groups],"ends":[round(b,3) for a,b in groups]},ensure_ascii=False,indent=1))
json.dump({"onsets":[round(a,3) for a,b in groups],"ends":[round(b,3) for a,b in groups]},open("work2/st.json","w"),ensure_ascii=False)
