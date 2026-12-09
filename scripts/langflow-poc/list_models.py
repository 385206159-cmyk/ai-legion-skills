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
    mm = cl.get('/api/v1/models', headers=h).json()
    for item in mm:
        if item.get('provider') == 'OpenAI Compatible':
            print('provider:', item['provider'], 'num_models=', item.get('num_models'))
            models = item.get('models', [])
            if models:
                print('model entry keys:', list(models[0].keys()))
            names = [m.get('model_name') for m in models]
            for n in names:
                print('  -', n)
