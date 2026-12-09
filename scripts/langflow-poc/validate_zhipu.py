# -*- coding: utf-8 -*-
import httpx, json
base = 'http://127.0.0.1:7860'
pw = None
for line in open(r'E:\langflow\.env', encoding='utf-8'):
    if line.strip().startswith('LANGFLOW_SUPERUSER_PASSWORD='):
        pw = line.split('=', 1)[1].strip()
sec = json.load(open(r'F:\cc\products\_dsh_home\bridge\secrets.local.json', encoding='utf-8'))
glm_key = sec['GLM_KEY']
with httpx.Client(timeout=20, base_url=base) as cl:
    tok = cl.post('/api/v1/login', data={'username': 'langflow', 'password': pw}).json()['access_token']
    h = {'Authorization': f'Bearer {tok}'}
    for m in ['glm-4-flash-250414', 'glm-z1-flash', 'glm-4-flash', 'glm-4.7-flash']:
        body = {'provider': 'OpenAI Compatible',
                'variables': {'OPENAI_COMPATIBLE_BASE_URL': 'https://open.bigmodel.cn/api/paas/v4',
                              'OPENAI_COMPATIBLE_API_KEY': glm_key},
                'model_name': m, 'model_type': 'llm'}
        r = cl.post('/api/v1/models/validate-provider', headers=h, json=body)
        try:
            print(m, '->', r.status_code, r.json())
        except Exception:
            print(m, '->', r.status_code, r.text[:200])
