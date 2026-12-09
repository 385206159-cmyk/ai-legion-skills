# -*- coding: utf-8 -*-
import httpx, json
base = 'http://127.0.0.1:7860'
secrets = json.load(open(r'F:\cc\products\_dsh_home\bridge\secrets.local.json', encoding='utf-8'))
key = secrets['GLM_KEY']
pw = None
for line in open(r'E:\langflow\.env', encoding='utf-8'):
    if line.strip().startswith('LANGFLOW_SUPERUSER_PASSWORD='):
        pw = line.split('=', 1)[1].strip()
with httpx.Client(timeout=15, base_url=base) as cl:
    tok = cl.post('/api/v1/login', data={'username': 'langflow', 'password': pw}).json()['access_token']
    h = {'Authorization': f'Bearer {tok}'}
    for name, vtype, val in [
        ('OPENAI_BASE_URL', 'Generic', 'https://open.bigmodel.cn/api/paas/v4'),
        ('OPENAI_API_KEY', 'Credential', key),
    ]:
        body = {'name': name, 'value': val, 'type': vtype, 'default_fields': []}
        r = cl.post('/api/v1/variables/', headers=h, json=body)
        print(name, r.status_code, r.text[:120])
