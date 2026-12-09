# -*- coding: utf-8 -*-
# 脱敏归档版：base_url 拼接二分探针。Langflow 实例 API Key 从环境变量 LANGFLOW_API_KEY 读，不内嵌。
import httpx, json, sys, time, os
base = 'http://127.0.0.1:7860'
flow_id = os.environ.get('LANGFLOW_FLOW_ID', '')
API_KEY = os.environ.get('LANGFLOW_API_KEY', '')
BASE_URL = sys.argv[1] if len(sys.argv) > 1 else 'https://open.bigmodel.cn/api/paas'
VAR_ID = os.environ.get('LANGFLOW_BASE_URL_VAR_ID', '')
pw = None
for line in open(r'E:\langflow\.env', encoding='utf-8'):
    if line.strip().startswith('LANGFLOW_SUPERUSER_PASSWORD='):
        pw = line.split('=', 1)[1].strip()
with httpx.Client(timeout=90, base_url=base) as cl:
    tok = cl.post('/api/v1/login', data={'username': 'langflow', 'password': pw}).json()['access_token']
    h = {'Authorization': f'Bearer {tok}'}
    r = cl.patch(f'/api/v1/variables/{VAR_ID}', headers=h,
                 json={'id': VAR_ID, 'name': 'OPENAI_COMPATIBLE_BASE_URL', 'type': 'Generic', 'value': BASE_URL, 'default_fields': []})
    print('patch', r.status_code, r.text[:120])
    body = {'input_value': '用一句话回答：1+1等于几', 'input_type': 'chat', 'output_type': 'chat'}
    t0 = time.time()
    rr = cl.post(f'/api/v1/run/{flow_id}', headers={'x-api-key': API_KEY}, json=body)
    print('run HTTP', rr.status_code, 'elapsed=%.2fs' % (time.time()-t0))
    print(rr.text[:500])
