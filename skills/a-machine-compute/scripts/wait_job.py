# -*- coding: utf-8 -*-
"""后台守候 A 机任务：每 30 秒查一次，完成/失败即退出并记录耗时。"""
import json, sys, time, urllib.request

BASE = "http://192.168.3.100:8188"
pid = sys.argv[1]
max_min = float(sys.argv[2]) if len(sys.argv) > 2 else 30
t0 = time.time()
log = []


def get(path, timeout=25):
    with urllib.request.urlopen(BASE + path, timeout=timeout) as r:
        return json.load(r)


while (time.time() - t0) / 60 < max_min:
    try:
        h = get("/history/" + pid)
        el = (time.time() - t0) / 60
        if pid in h:
            d = h[pid]
            st = d.get("status", {})
            outs = d.get("outputs", {})
            line = f"[{time.strftime('%H:%M:%S')}] 完成 用时约{el:.1f}分钟 status={st.get('status_str')} outputs={json.dumps(outs, ensure_ascii=False)[:900]}"
            print(line, flush=True)
            break
        q = get("/queue")
        running = [x[1] for x in q.get("queue_running", [])]
        if pid not in running:
            time.sleep(30)
            h2 = get("/history/" + pid)
            if pid not in h2:
                print(f"[{time.strftime('%H:%M:%S')}] 任务已脱离队列且无 history（疑失败），已过 {el:.1f} 分钟", flush=True)
                break
        if int(el * 2) % 10 == 0:
            print(f"[{time.strftime('%H:%M:%S')}] 仍在跑 {el:.1f} 分钟", flush=True)
    except Exception as e:
        print("poll err:", e, flush=True)
    time.sleep(30)
else:
    print(f"超时 {max_min} 分钟未完成", flush=True)
