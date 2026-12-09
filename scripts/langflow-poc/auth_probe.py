# -*- coding: utf-8 -*-
import json, httpx, re

base = 'http://127.0.0.1:7860'
# 读 .env 密码
pw = None
for line in open(r'E:\langflow\.env', encoding='utf-8'):
    line = line.strip()
    if line.startswith('LANGFLOW_SUPERUSER_PASSWORD='):
        pw = line.split('=', 1)[1].strip()
user = 'langflow'

with httpx.Client(timeout=15, base_url=base) as cl:
    r = cl.post('/api/v1/login', data={'username': user, 'password': pw})
    print('login', r.status_code)
    r.raise_for_status()
    tok = r.json()['access_token']
    h = {'Authorization': f'Bearer {tok}'}

    for ep in ['/api/v1/models/providers', '/api/v1/models/provider-descriptors', '/api/v1/models/provider-variable-mapping']:
        rr = cl.get(ep, headers=h)
        print('\n===', ep, rr.status_code)
        try:
            data = rr.json()
        except Exception:
            print(rr.text[:300]); continue
        s = json.dumps(data, ensure_ascii=False)
        # 只打印含 compatible/openai 的片段
        if isinstance(data, list):
            for item in data:
                blob = json.dumps(item, ensure_ascii=False)
                if 'compatible' in blob.lower() or 'openai' in blob.lower():
                    print(json.dumps(item, ensure_ascii=False)[:600])
        elif isinstance(data, dict):
            for k, v in data.items():
                blob = json.dumps(v, ensure_ascii=False)
                if 'compatible' in (k+blob).lower() or 'openai' in (k+blob).lower():
                    print(k, '=>', blob[:600])
