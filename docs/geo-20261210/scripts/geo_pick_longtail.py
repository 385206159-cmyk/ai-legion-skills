import json, os, re

OUT = r'F:\cc\products\_dsh_home\out\geo_bench'
stats = json.load(open(os.path.join(OUT, 'q_stats.json'), encoding='utf-8'))

GEN = re.compile(r'(baike|zhihu|gov\.cn|sohu|toutiao|thepaper|jobui|aiqicha|tianyancha|map\.baidu|wikipedia|csdn|bilibili|douyin|xiaohongshu|jianshu|163\.com|sina|ifeng|qq\.com)')
BIZ = re.compile(r'(多少钱|报价|价格|预算|费用|工期|多久|哪家|找谁|怎么选|如何选|靠不靠谱|靠谱|本地|附近|当面|上门|富阳|杭州|浙江|外贸|独立站|跨境|小程序|官网|网站|建站|AI|本地化|部署|私有|客服|售后|合同|发票|案例|效果|排名|SEO|谷歌|Google|收录|流量|询盘|获客)')

rows = []
for k, v in stats.items():
    if not v['q']:
        continue
    jacs = [x for x in (v['jac_bd'], v['jac_bs'], v['jac_ds']) if x is not None]
    maxj = max(jacs) if jacs else 0.0
    eng = sum(1 for n in (v['bing_n'], v['so_n'], v['ddg_n']) if n > 0)
    rows.append({**v, 'maxj': maxj, 'eng': eng})

# 长尾候选：新题(>=121) 或 问句长度>=18，且至少两引擎有数据，且重合度低
cand = [r for r in rows if r['eng'] >= 2 and r['maxj'] <= 0.20 and (r['is_new'] or len(r['q']) >= 18)]
cand.sort(key=lambda r: (not BIZ.search(r['q']), r['maxj'], -len(r['q'])))
print('候选数', len(cand), '/ 全部题', len(rows))
for r in cand[:70]:
    print(f"[{r['line']}:{r['n']}] j={r['maxj']:.2f} eng={r['eng']} b={r['bing_n']} s={r['so_n']} d={r['ddg_n']} | {r['q']}")

json.dump(cand, open(os.path.join(OUT, 'longtail_cand.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
