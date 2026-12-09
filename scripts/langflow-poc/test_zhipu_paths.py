# -*- coding: utf-8 -*-
import json, time, httpx, sys
# 读 GLM_KEY
secrets = json.load(open(r'F:\cc\products\_dsh_home\bridge\secrets.local.json', encoding='utf-8'))
key = secrets['GLM_KEY']
base = 'https://open.bigmodel.cn/api/paas/v4'
# 直连 openai SDK 风格：裸 httpx 先验证 v4/chat/completions 与 /v1 别名
for path in ['/chat/completions', '/v1/chat/completions']:
    t0 = time.time()
    r = httpx.post(base + path, headers={'Authorization': f'Bearer {key}'},
                   json={'model': 'glm-4-flash', 'messages': [{'role': 'user', 'content': '用一句话回答：1+1等于几'}], 'stream': False},
                   timeout=30)
    print(path, r.status_code, '%.2fs' % (time.time()-t0), r.text[:160])
