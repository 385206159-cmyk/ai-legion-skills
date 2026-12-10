# -*- utf-8 -*-
"""生成 GEO 收口报告（波动表 + 360 缺口 + 第二批 8 页 45 题）md + html"""
import json, os, html

OUT = r'F:\cc\products\_dsh_home\out\geo_bench'
data = json.load(open(os.path.join(OUT, 'geo_closeout.json'), encoding='utf-8'))
wave, left = data['wave'], data['left']

BATCH2 = [
 ('B1', '规格书与型号组织：LED、紧固件、印刷耗材、汽配怎么放才不乱',
  ['line3:121', 'line3:134', 'line3:145', 'line3:130', 'line3:138'],
  ['一个产品一页规格书，PDF 与网页同源，改一次两处同步',
   '紧固件按「规格族 → 直径/长度 → 单规格」三层，不做一张巨表',
   '印刷耗材写适配机型清单，把「不适用」也写出来',
   '汽配按「车型 → 年款 → 件号」三层，配 OE 号检索',
   '不锈钢给材质对照表（牌号/成分/用途/对应国际标准）']),
 ('B2', '检测、认证与售后承诺：校准、检测报告、响应时间',
  ['line3:141', 'line3:133', 'line3:153', 'line3:128', 'line3:149'],
  ['检测仪器：写校准周期、校准方式、是否第三方',
   '改性料：检测报告放批次号，可追溯到生产日期',
   '实验设备：售后响应时间写进合同，不用「尽快」',
   '食品机械：清洗与材质标准（食品级不锈钢牌号）',
   '金属表面处理：工艺线长度与最大件尺寸，决定能不能接单']),
 ('B3', '设备清单、产能与选型辅助：模具、非标、货架、仓储、液压',
  ['line3:124', 'line3:160', 'line3:144', 'line3:156', 'line3:142', 'line3:136', 'line3:152'],
  ['模具：设备清单 + 精度参数 + 最大模具尺寸',
   '非标自动化：给节拍与良率数据，注明测试条件',
   '货架仓储：放布局方案示例（平面图 + 承重）',
   '仓储物流设备：安装案例带现场照片与工期',
   '液压件：维修配件目录按型号索引，标常备库存',
   '木工机械：操作视频 30 秒，拍上料与出料']),
 ('B4', '小厂与替代方案：弹簧五金值不值得做、包装报价计算器、滤芯周期',
  ['line3:129', 'line3:123', 'line3:137'],
  ['弹簧五金小厂：先算询盘成本，再决定做不做官网',
   '报价计算器：只做标准件，非标引导到人工报价',
   '滤芯耗材：把替换周期做成表（工况 → 周期），配提醒服务']),
 ('B5', '外贸补充：官网英文版、样品申请、机械参数表、欧洲增值税',
  ['line1:138', 'line2:147', 'line2:150', 'line2:130'],
  ['只做中文的官网会丢掉搜索型外贸客户，英文版不必整站翻译，先做首页+产品线+联系页',
   '纺织面料：样品申请流程线上化（选样 → 填表 → 运费规则）',
   '机械设备：参数表用「型号 × 参数」矩阵，支持导出 PDF',
   '欧洲增值税：不注册会被平台/清关卡住，写清谁承担']),
 ('B6', 'AI 场景能不能做：客服接电话、读合同、写周报、术语与离线',
  ['line4:144', 'line4:135', 'line4:152', 'line4:160', 'line4:132', 'line4:126', 'line4:137', 'line4:150'],
  ['AI 客服接电话：ASR + 知识库 + TTS，先做转人工兜底',
   '读合同：抽取字段 + 条款比对，输出待人工确认项',
   '写周报：模板 + 数据接口，避免凭空生成',
   '行业术语：术语表 + 微调，先测准确率再上线',
   '离线可用、接企业微信、PDF 扫描件、表格数字：逐项给可行与代价']),
 ('B7', 'AI 选型与成本：一台电脑够不够、开源还是买 API、自己训练还是改提示',
  ['line4:146', 'line4:131', 'line4:141', 'line4:124', 'line4:133', 'line4:154', 'line4:143', 'line4:156'],
  ['一台电脑给全公司：并发上限与排队策略先算清',
   '十人规模：本地部署往往过度，先算 API 成本',
   '本地 vs 云端一年成本：给算式与假设',
   '开源模型 vs 买 API：维护人力算进去',
   '回答不准：先改提示词与检索，再谈训练',
   '几十 G 模型传输、操作系统要求、响应慢的归因']),
 ('B8', 'AI 治理与培训：权限、涉密、幻觉约束、员工上手',
  ['line4:139', 'line4:128', 'line4:145', 'line4:127', 'line4:149', 'line4:157'],
  ['权限：按角色分级，管理层与普通员工不同库',
   '涉密文档：不上云的边界条件与审计留痕',
   '幻觉约束：引用来源 + 拒答规则 + 人工复核点',
   '培训：一次上手会 + 三份场景卡片，按周复盘',
   'IT 只有一个人是否现实：给最小可运维方案',
   '演示用本地还是云端：按网络与数据敏感度选']),
]

stats = json.load(open(os.path.join(OUT, 'q_stats.json'), encoding='utf-8'))
cov = json.load(open(os.path.join(OUT, 'cov_summary.json'), encoding='utf-8'))

def qline(key):
    ln, n = key.split(':')
    s = stats['%s:%s' % (ln, n)]
    return ln, int(n), s['q']

md = []
md.append('# GEO 收口报告（2026-12-10）')
md.append('')
md.append('这份报告只做三件事：把「同一题跑两轮，答案稳不稳」量化；把 360 的缺口摊开；把没进 20 篇清单的 45 条题排成第二批 8 页。')
md.append('')
md.append('## 一、Bing 轮次波动：结果集稳，首位不稳')
md.append('')
md.append('| 业务线 | 可比题数 | 首位相同 | 前 3 保持率 | 结果集重合（Jaccard） |')
md.append('| ------ | ------ | ------ | ------ | ------ |')
for r in wave:
    md.append('| %s | %d | %.0f%% | %.2f | %.2f |' % (
        {'line1': '建站官网', 'line2': '外贸独立站', 'line3': '行业官网', 'line4': 'AI 本地化'}[r['line']],
        r['n'], r['top1_same_rate'] * 100, r['top3_keep'], r['set_jaccard']))
md.append('')
md.append('- 读法：同一题跑两轮，结果集有 72%–78% 是同一批域名，但**首位有 16%–22% 的题换人**，前 3 名只保住 0.64–0.70。')
md.append('- 含义：不存在「某个位置被谁长期占住」，排上去以后要按周复测，不能按一次结果定输赢。')
md.append('- 这也解释了为什么清单里那些 Jaccard≈0 的长尾题值得先写：不是竞争激烈，是压根没人给出稳定答案。')
md.append('')
md.append('## 二、360 缺口：新题一条没补上')
md.append('')
md.append('| 业务线 | 总题 | 360 有效题 | 新题（121-160）有效 |')
md.append('| ------ | ---- | ---- | ---- |')
for ln, name in [('line1', '建站官网'), ('line2', '外贸独立站'), ('line3', '行业官网'), ('line4', 'AI 本地化')]:
    s = cov[ln]
    md.append('| %s | %d | %d | %d / %d |' % (name, s['q_total'], s['so_ok'], s['so_new_ok'], s['so_new_total']))
md.append('')
md.append('- 原因：本机 IP 被 360 判异常，搜索页弹滑块；移动端与代理出口同样被拦，已写进 `rules/geo_engines.md`。')
md.append('- 恢复后一条命令补完：`powershell -File F:\\cc\\products\\_dsh_home\\worker\\so_backfill.ps1`（按 line1 → line4 → line2 → line3，每轮间隔 10 分钟，跑满即停）。')
md.append('')
md.append('## 三、第二批 8 页（45 条题，全部有原话支撑）')
md.append('')
for bid, title, keys, points in BATCH2:
    md.append('### %s. %s' % (bid, title))
    md.append('')
    for k in keys:
        ln, n, q = qline(k)
        md.append('- %s:%d %s' % (ln, n, q))
    md.append('')
    for p in points:
        md.append('  - 写法：%s' % p)
    md.append('')

md.append('## 四、还剩下的动作')
md.append('')
md.append('1. 360 滑块：需要人工过一次，之后跑上面的补跑脚本（我这边不做绕过）。')
md.append('2. 行业线继续扩题：25 个行业 × 12 题，扩完再判一轮，第二批里 B1-B4 会跟着变厚。')
md.append('3. 页面部署：20 篇清单目前只在本地，等第一批写完再上站，不提前放出去。')
md.append('')

p_md = os.path.join(OUT, 'GEO收口报告_20261210.md')
open(p_md, 'w', encoding='utf-8').write('\n'.join(md))

def esc(s): return html.escape(s)
h = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
     '<title>GEO 收口报告 2026-12-10</title><style>',
     'body{max-width:940px;margin:0 auto;padding:32px 18px;font:16px/1.8 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#1a1a1a}',
     'h1{font-size:28px;margin:0 0 6px}h2{font-size:21px;margin:34px 0 10px;border-left:4px solid #2f6feb;padding-left:10px}',
     'h3{font-size:17px;margin:24px 0 6px}table{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}',
     'th,td{border:1px solid #e3e6ea;padding:7px 9px}th{background:#f6f8fa}.muted{color:#6b7280}',
     'code{background:#f2f3f5;padding:1px 5px;border-radius:4px}li{margin:3px 0}</style></head><body>',
     '<h1>GEO 收口报告</h1><p class="muted">2026-12-10 ｜ 639 题 · Bing 三轮 · DuckDuckGo 双轮</p>',
     '<p>只做三件事：量化「同题两轮答案稳不稳」；摊开 360 缺口；把没进 20 篇的 45 条题排成第二批 8 页。</p>',
     '<h2>一、Bing 轮次波动：结果集稳，首位不稳</h2><table><tr><th>业务线</th><th>可比题数</th><th>首位相同</th><th>前 3 保持率</th><th>结果集重合</th></tr>']
nm = {'line1': '建站官网', 'line2': '外贸独立站', 'line3': '行业官网', 'line4': 'AI 本地化'}
for r in wave:
    h.append('<tr><td>%s</td><td>%d</td><td>%.0f%%</td><td>%.2f</td><td>%.2f</td></tr>' % (nm[r['line']], r['n'], r['top1_same_rate'] * 100, r['top3_keep'], r['set_jaccard']))
h.append('</table><ul><li>同题两轮，结果集 72%-78% 相同，但首位有 16%-22% 换人，前 3 名只保住 0.64-0.70。</li>'
         '<li>结论：没有位置被长期占住，排上去要按周复测；长尾题不是竞争激烈，是没人给稳定答案。</li></ul>')
h.append('<h2>二、360 缺口：新题一条没补上</h2><table><tr><th>业务线</th><th>总题</th><th>360 有效题</th><th>新题有效</th></tr>')
for ln in ['line1', 'line2', 'line3', 'line4']:
    s = cov[ln]
    h.append('<tr><td>%s</td><td>%d</td><td>%d</td><td>%d / %d</td></tr>' % (nm[ln], s['q_total'], s['so_ok'], s['so_new_ok'], s['so_new_total']))
h.append('</table><p>原因：本机 IP 被 360 判异常弹滑块，移动端与代理出口同样被拦。恢复后一条命令补完：<code>powershell -File F:\\cc\\products\\_dsh_home\\worker\\so_backfill.ps1</code></p>')
h.append('<h2>三、第二批 8 页（45 条题）</h2>')
for bid, title, keys, points in BATCH2:
    h.append('<h3>%s. %s</h3><ul>' % (bid, esc(title)))
    for k in keys:
        ln, n, q = qline(k)
        h.append('<li><code>%s:%d</code> %s</li>' % (ln, n, esc(q)))
    h.append('</ul><ul>')
    for p in points:
        h.append('<li>写法：%s</li>' % esc(p))
    h.append('</ul>')
h.append('<h2>四、剩下的动作</h2><ol><li>360 滑块需人工过一次，之后跑补跑脚本。</li>'
         '<li>行业线扩题：25 行业 × 12 题。</li><li>20 篇清单暂不部署，等第一批写完再上站。</li></ol></body></html>')
p_html = os.path.join(OUT, 'GEO收口报告_20261210.html')
open(p_html, 'w', encoding='utf-8').write(''.join(h))
print(p_md, os.path.getsize(p_md))
print(p_html, os.path.getsize(p_html))
print('BATCH2 覆盖题数:', len({k for _, _, keys, _ in BATCH2 for k in keys}))
