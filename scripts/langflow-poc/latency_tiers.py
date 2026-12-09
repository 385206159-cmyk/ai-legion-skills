# -*- coding: utf-8 -*-
"""分层延迟实测（2026-12-09）：量化串行接力对延迟的放大。
模型 glm-4-flash，智谱 v4。key 仅脚本内使用，不回显、不入库；结果落 latency_tiers.json。

分层口径：
  L0 裸 HTTP 流式直连：TTFT(首chunk) / total / chunks
  L1 单节点 ChatOpenAI invoke：total（3 次中位）
  L2 双节点串行：A 输出喂给 B，total（3 次中位）
  L4 接力链：1/2/3 次串行调用 total（3 次中位），看累积放大曲线
"""
import json, time, statistics, httpx
from langchain_openai import ChatOpenAI

secrets = json.load(open(r'F:\cc\products\_dsh_home\bridge\secrets.local.json', encoding='utf-8'))
KEY = secrets['GLM_KEY']
BASE = 'https://open.bigmodel.cn/api/paas/v4'
MODEL = 'glm-4-flash'
N_RUN = 3

llm = ChatOpenAI(base_url=BASE, api_key=KEY, model=MODEL, temperature=0)

def l0_http():
    body = {"model": MODEL, "messages": [{"role": "user", "content": "用一句话回答：1+1等于几"}], "max_tokens": 16, "stream": True}
    h = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
    t0 = time.time(); ttft = None; n = 0
    with httpx.Client(timeout=15) as cl:
        with cl.stream("POST", BASE + "/chat/completions", headers=h, json=body) as r:
            if r.status_code != 200:
                return {"status": r.status_code, "err": r.read().decode("utf-8", "ignore")[:160]}
            for line in r.iter_lines():
                if line and line.startswith("data:"):
                    n += 1
                    if ttft is None:
                        ttft = time.time() - t0
    return {"ttft": round(ttft or 0, 3), "total": round(time.time() - t0, 3), "chunks": n}

def l1_once():
    t0 = time.time(); llm.invoke("用一句话回答：1+1等于几"); return round(time.time() - t0, 3)

def l2_serial():
    t0 = time.time()
    a = llm.invoke("用一句话回答：1+1等于几").content
    llm.invoke(f"把这句话再复述一遍：{a}")
    return round(time.time() - t0, 3)

def chain(n):
    t0 = time.time(); msg = "用一句话回答：1+1等于几"
    for _ in range(n):
        msg = llm.invoke(msg).content
    return round(time.time() - t0, 3)

def median(fn, n=N_RUN):
    vals = [fn() for _ in range(n)]
    return {"runs": vals, "median": round(statistics.median(vals), 3)}

out = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "model": MODEL, "base": BASE, "n_run": N_RUN}

print("== L0 裸 HTTP 流式 ==")
out["L0_raw_http"] = l0_http(); print(json.dumps(out["L0_raw_http"], ensure_ascii=False))

print("\n== L1 单节点 ==")
out["L1_single"] = median(l1_once); print(json.dumps(out["L1_single"], ensure_ascii=False))

print("\n== L2 双节点串行 ==")
out["L2_two_serial"] = median(l2_serial); print(json.dumps(out["L2_two_serial"], ensure_ascii=False))

print("\n== L4 接力链 ==")
out["L4_chain"] = {str(n): median(lambda: chain(n)) for n in (1, 2, 3)}
for n, v in out["L4_chain"].items():
    print(f"chain x{n}: {json.dumps(v, ensure_ascii=False)}")

# 增量与放大
l1 = out["L1_single"]["median"]; l2 = out["L2_two_serial"]["median"]
out["delta"] = {
    "L2_minus_L1": round(l2 - l1, 3),
    "per_extra_hop": "L2-L1 即第二个节点增量（含上下文拼装）",
}
json.dump(out, open(r'E:\langflow\latency_tiers.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print("\nsaved E:\\langflow\\latency_tiers.json")
