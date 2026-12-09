# -*- coding: utf-8 -*-
"""综合探活：两份 secrets 里所有模型网关，GET /models + 短 chat 探针。
key 仅在脚本内使用，不回显、不入库。结果落 E:\\langflow\\probe_all.json。"""
import json, time, httpx, os, datetime

BRIDGE = r'F:\cc\products\_dsh_home\bridge'
LEGION = r'F:\cc\products\ai-legion\legion\bridge\secrets.local.json'
LOCAL  = os.path.join(BRIDGE, 'secrets.local.json')

def load(p):
    try:
        return json.load(open(p, encoding='utf-8')) or {}
    except Exception:
        return {}

loc, leg = load(LOCAL), load(LEGION)
def g(k):
    return loc.get(k) or leg.get(k) or ""

# (标签, base, key, model, auth_scheme)  auth: bearer / x-api-key
CH = [
    ("loomy",        g("LOOMY_LOCAL_BASE"), g("LOOMY_LOCAL_KEY"), "spark-x", "bearer"),
    ("loomy_a(局域网)","http://192.168.50.3:17891/v1", g("LOOMY_LOCAL_KEY"), "spark-x", "bearer"),
    ("doubao-local", g("DOUBAO_LOCAL_BASE"), g("DOUBAO_LOCAL_KEY"), "auto", "bearer"),
    ("trae-local",   g("TRAE_LOCAL_BASE"),  g("TRAE_LOCAL_KEY"),  "claude-sonnet-4-6", "bearer"),
    ("wb-local",     g("WB_LOCAL_BASE"),    g("WB_LOCAL_KEY"),    "glm-5.2", "bearer"),
    ("codebuddy-official", "https://www.codebuddy.ai/v2", g("CODEBUDDY_OFFICIAL_API_KEY"), "claude-opus-4.6", "x-api-key"),
    ("openrouter",   "https://openrouter.ai/api/v1", g("OPENROUTER_KEY"), "openrouter/auto", "bearer"),
    ("intern",       g("INTERN_BASE_URL"),  g("INTERN_KEY"),      "gpt-6.1-sol", "bearer"),
    ("zhipu-flash",  "https://open.bigmodel.cn/api/paas/v4", g("GLM_KEY"), "glm-4-flash", "bearer"),
]

def models_ok(base, key, scheme):
    try:
        h = {"Authorization": f"Bearer {key}"} if scheme == "bearer" else {"X-Api-Key": key}
        r = httpx.get(base.rstrip("/") + "/models", headers=h, timeout=6, follow_redirects=False)
        return r.status_code, r.text[:120]
    except Exception as e:
        return None, repr(e)[:120]

def chat_probe(base, key, model, scheme):
    body = {"model": model, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 16, "stream": True}
    h = {"Content-Type": "application/json"}
    if scheme == "bearer":
        h["Authorization"] = f"Bearer {key}"
    else:
        h["X-Api-Key"] = key
    t0 = time.time(); ttft = None; n = 0
    try:
        with httpx.Client(timeout=15) as cl:
            with cl.stream("POST", base.rstrip("/") + "/chat/completions", headers=h, json=body) as r:
                if r.status_code != 200:
                    return {"status": r.status_code, "err": r.read().decode("utf-8", "ignore")[:160]}
                for line in r.iter_lines():
                    if line and line.startswith("data:"):
                        n += 1
                        if ttft is None: ttft = time.time() - t0
        return {"ok": True, "ttft": round(ttft or 0, 3), "total": round(time.time() - t0, 3), "chunks": n}
    except Exception as e:
        return {"ok": False, "err": repr(e)[:160]}

out = {"at": datetime.datetime.now().isoformat(timespec="seconds"), "rows": []}
for tag, base, key, model, scheme in CH:
    row = {"tag": tag, "base": base, "model": model}
    if not base or not key:
        row["skip"] = "missing base/key"
        out["rows"].append(row); print(tag, "SKIP missing"); continue
    mcode, mtext = models_ok(base, key, scheme)
    row["models_status"] = mcode
    row["models_note"] = mtext
    row["chat"] = chat_probe(base, key, model, scheme)
    out["rows"].append(row)
    print(f"{tag:22} models={mcode} chat={json.dumps(row['chat'], ensure_ascii=False)[:140]}")

json.dump(out, open(r'E:\langflow\probe_all.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print("\nsaved E:\\langflow\\probe_all.json")
