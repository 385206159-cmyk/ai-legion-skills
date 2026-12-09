# -*- coding: utf-8 -*-
import httpx, json
base = 'http://127.0.0.1:7860'
pw = None
for line in open(r'E:\langflow\.env', encoding='utf-8'):
    if line.strip().startswith('LANGFLOW_SUPERUSER_PASSWORD='):
        pw = line.split('=', 1)[1].strip()
with httpx.Client(timeout=15, base_url=base) as cl:
    tok = cl.post('/api/v1/login', data={'username': 'langflow', 'password': pw}).json()['access_token']
    h = {'Authorization': f'Bearer {tok}'}
    r = cl.get('/api/v1/flows/', headers=h)
    print('flows', r.status_code)
    data = r.json()
    flows = data if isinstance(data, list) else data.get('flows', [])
    for f in flows:
        print(' -', f.get('id'), '|', f.get('name'))
