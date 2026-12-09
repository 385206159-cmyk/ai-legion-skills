# -*- coding: utf-8 -*-
import json, time, httpx
secrets = json.load(open(r'F:\cc\products\_dsh_home\bridge\secrets.local.json', encoding='utf-8'))
key = secrets['GLM_KEY']
url = 'https://open.bigmodel.cn/api/paas/v4/chat/completions'
hdr = {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json',
       'User-Agent': 'Python-urllib/3.11'}
models = ['glm-4.7-flash', 'glm-4-flash-250414', 'glm-z1-flash', 'glm-4-flash']
for m in models:
    body = {'model': m, 'messages': [{'role': 'user', 'content': '用一句话回答：1+1等于几'}],
            'max_tokens': 32, 'stream': True}
    t0 = time.time(); ttft = None; n = 0
    try:
        with httpx.Client(timeout=15) as cl:
            with cl.stream('POST', url, headers=hdr, json=body) as r:
                if r.status_code != 200:
                    print(f'{m}: HTTP {r.status_code} {r.read().decode("utf-8","ignore")[:140]}'); continue
                for line in r.iter_lines():
                    if line and line.startswith('data:'):
                        n += 1
                        if ttft is None: ttft = time.time() - t0
        print(f'{m}: OK  TTFT={ttft:.3f}s  total={time.time()-t0:.3f}s  chunks={n}')
    except Exception as e:
        print(f'{m}: ERR {repr(e)[:140]}')
