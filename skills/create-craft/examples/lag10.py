# -*- coding: utf-8 -*-
"""用"有声帧 vs 静音帧 的嘴部开合差异"来定 LAG（类别可分性，不看相位）"""
import numpy as np
from lag9 import lip_signal, tl, e, T
hook=lip_signal("work2/dh_hook6.mp4"); end=lip_signal("work2/dh_end6.mp4")
def sep(clip,seg,lag):
    t0=tl[seg][0]; t1=min(tl[seg][1],T); ts=np.arange(t0,t1,0.02)  # 50Hz 采样
    v=[]; a=[]
    for t in ts:
        fi=int((t-t0)*25)-lag
        if 0<=fi<len(clip):
            v.append(clip[fi]); a.append(e[int(t*100)])
    v=np.array(v); a=np.array(a)
    if len(v)<10: return -9
    hi=v[a>0.22]; lo=v[a<0.05]
    if len(hi)<5 or len(lo)<5: return -9
    return float(hi.mean()-lo.mean())
for name,clip,seg in (("hook",hook,0),("end",end,5)):
    row=[(lag,round(sep(clip,seg,lag),4)) for lag in range(-16,13,2)]
    best=max(row,key=lambda r:r[1])
    print(name,"best",best,"曲线",row)
