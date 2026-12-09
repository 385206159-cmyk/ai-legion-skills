# -*- coding: utf-8 -*-
import json, httpx, sys

base = 'http://127.0.0.1:7860'
# 超管密码
pw = None
for line in open(r'E:\langflow\.env', encoding='utf-8'):
    if line.strip().startswith('LANGFLOW_SUPERUSER_PASSWORD='):
        pw = line.split('=', 1)[1].strip()
# GLM key
sec = json.load(open(r'F:\cc\products\_dsh_home\bridge\secrets.local.json', encoding='utf-8'))
glm_key = sec['GLM_KEY']
zhipu_base = 'https://open.bigmodel.cn/api/paas/v4'

def post_var(cl, h, name, value, vtype):
    r = cl.post('/api/v1/variables/', headers=h, json={'name': name, 'value': value, 'type': vtype, 'default_fields': []})
    print(f'POST {name}: HTTP {r.status_code}', '' if r.status_code in (200,201) else r.text[:300])
    return r

with httpx.Client(timeout=20, base_url=base) as cl:
    r = cl.post('/api/v1/login', data={'username': 'langflow', 'password': pw})
    r.raise_for_status(); tok = r.json()['access_token']
    h = {'Authorization': f'Bearer {tok}'}

    # 1) base_url（非密，Generic）
    post_var(cl, h, 'OPENAI_COMPATIBLE_BASE_URL', zhipu_base, 'Generic')
    # 2) api_key（密，Credential）；保存时后端跑连通校验
    post_var(cl, h, 'OPENAI_COMPATIBLE_API_KEY', glm_key, 'Credential')
    # 3) 回读变量
    rr = cl.get('/api/v1/variables/', headers=h)
    print('\n=== saved variables ===')
    for v in rr.json():
        print(' -', v.get('name'), '| type=', v.get('type'))

    # 4) 看 provider 是否 configured / 发现模型
    mm = cl.get('/api/v1/models', headers=h)
    print('\n=== models list HTTP', mm.status_code, '===')
    try:
        for item in mm.json():
            blob = json.dumps(item, ensure_ascii=False)
            if 'Compatible' in blob or 'compatible' in blob:
                print(json.dumps({k: item.get(k) for k in ('provider','display_name','num_models','is_enabled','is_configured')}, ensure_ascii=False))
                for m in item.get('models', [])[:10]:
                    print('   model:', m.get('id') or m.get('name'))
    except Exception as e:
        print('parse err', repr(e), mm.text[:300])
