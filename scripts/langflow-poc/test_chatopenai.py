# -*- coding: utf-8 -*-
import json, time
from langchain_openai import ChatOpenAI
secrets = json.load(open(r'F:\cc\products\_dsh_home\bridge\secrets.local.json', encoding='utf-8'))
key = secrets['GLM_KEY']
llm = ChatOpenAI(base_url='https://open.bigmodel.cn/api/paas/v4', api_key=key, model='glm-4-flash', temperature=0)
t0 = time.time()
r = llm.invoke('用一句话回答：1+1等于几')
print('OK %.2fs' % (time.time()-t0))
print('answer:', r.content)
