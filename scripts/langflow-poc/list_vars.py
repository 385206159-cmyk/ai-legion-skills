# -*- coding: utf-8 -*-
import httpx, json
base = 'http://127.0.0.1:7860'
pw = None
for line in open(r'E:\langflow\.env', encoding='utf-8'):
    if line.strip().startswith('LANGFLOW_SUPERUSER_PASSWORD='):
        pw = line.split('=', 1)[1].strip()
with httpx.Client(timeout=15, base_url=base) as cl:
    r = cl.post('/api/v1/login', data={'username': 'langflow', 'password': pw})
    tok = r.json()['access_token']; h = {'Authorization': f'Bearer {tok}'}
    rr = cl.get('/api/v1/variables/', headers=h)
    print('variables', rr.status_code)
    for v in rr.json():
        print(' -', v.get('name'), '| type=', v.get('type'), '| id=', v.get('id'))
