# -*- utf-8 -*-
"""生成 /delivery.html（报价与交付清单，原创口径页）+ /facts.json（机器可读事实）"""
import os, json

OUT = r"F:\cc\products\_dsh_home\out\geo_bench"
MAIN = "https://www.youxindev.cn"
DATE = "2026-12-12"
STAMP = "20261212"

TITLE = "建站报价与交付清单（2026-12 版）：6800 起和 1.28 万差在哪"
DESC = ("同样说做网站，官网 6800 起和标准站 1.28 万的差别在栏目数、后台权限、结构化数据和上线后维护，"
        "不在设计好不好看。四档报价、工期节点、上线验收清单与常见增项，全部写在一页上。")

TABLES = {
 "price": [
  ["项目", "官网（6800 元起）", "标准站（1.28 万元）", "小程序（3000 元起）"],
  ["页面数量", "首页 + 4 个栏目页", "首页 + 5 个栏目页，含案例或产品页", "按功能页计，常见 5–8 页"],
  ["后台", "可改文字与图片", "可改文字、图片、价格区间", "商品或预约内容可自己维护"],
  ["收录工程", "唯一标题描述、sitemap、canonical", "加结构化数据、内链、收录监测", "加分享卡片与页面路径"],
  ["询盘去向", "表单发到邮箱", "表单落自有后台并邮件通知", "下单或预约记录落后台"],
  ["上线后", "30 天修 bug", "30 天修 bug + 一次操作培训", "30 天修 bug"],
  ["工期", "7 个工作日", "10 个工作日", "7–12 个工作日"],
  ["适合谁", "先有官网页、能接电话和微信", "要靠搜索和内容带咨询", "客户习惯在微信里下单或预约"],
 ],
 "stage": [
  ["阶段", "天数", "你要准备什么"],
  ["谈需求与报价", "第 1 天", "现有域名、旧站、想主推的 3 个业务"],
  ["资料与栏目确认", "第 2–3 天", "公司介绍、产品图、资质、联系方式"],
  ["设计与页面搭建", "第 4–7 天", "确认首页方向，中途只改一次大方向"],
  ["内容填入与收录配置", "第 8–10 天", "提供案例授权、确认价格区间"],
  ["验收与上线", "第 11–12 天", "按验收清单逐条过，确认后切域名"],
 ],
 "extra": [
  ["常见增项", "是否包含", "说明"],
  ["域名", "不含", "已有域名可继续用；新买按注册商实价，不加价"],
  ["云服务器", "不含", "按配置实报，或你用现有服务器"],
  ["ICP 备案", "协助", "资料我们整理，提交与审核由你主体完成"],
  ["多语言", "另计", "先确认要哪几种语言，再给区间"],
  ["在线支付", "另计", "要接支付就先确认主体资质与通道"],
  ["短信与地图接口", "另计", "按服务商实价，不加价"],
 ],
 "no": [
  ["不做的事", "原因"],
  ["不群发、不打冷电话", "买来的名单转化差，还容易被投诉"],
  ["不承诺搜索名次", "名次受竞争与站点历史影响，只能按周给数据"],
  ["不先低价后加项", "报价写进合同，增项事先列明"],
  ["不用现成模板套壳", "标准站起为定制视觉，代码与页面归你"],
 ],
 "check": [
 "首页在手机上 3 秒内能打开，首屏能看到做什么、在哪、怎么联系",
 "每个页面有唯一标题与描述，不重复",
 "sitemap.xml 可访问，包含全部要收录的页面",
 "每个页面 canonical 指向自己，不跨域",
 "结构化数据能被检测工具读出，不报错",
 "询盘表单真实提交一次，邮箱或后台能收到",
 "后台账号能登录，改一段文字能生效",
 "图片压缩过，不拖慢首屏",
 "404 页面有返回入口，不是空白",
 "域名解析与 https 证书正常，不带 www 与带 www 都能开",
 "备案信息与页脚主体一致",
 "交付清单逐条签字，未完成项写明时间",
 ],
}

FAQ = [
 ("官网 6800 起和标准站 1.28 万，差在哪？",
  "差在栏目数量、后台权限、收录工程和上线后维护：6800 起是首页加 4 个栏目页、基础收录配置、表单发邮箱；"
  "1.28 万含 5 个栏目页与案例页、可视化后台、结构化数据与内链、收录监测，以及一次操作培训。"),
 ("工期为什么是 7–12 个工作日？",
  "官网 7 个工作日、标准站 10 个工作日、小程序 7–12 个工作日。计时从资料齐备开始，"
  "资料补齐前不计工期；中途大改方向会顺延，顺延天数事先写进合同。"),
 ("报价里不包含什么？",
  "域名、云服务器、ICP 备案审核、多语言、在线支付、短信与地图接口不包含在内。"
  "域名和服务器按实价代付不加价；备案我们整理资料，提交与审核由你主体完成。"),
 ("怎么判断做出来的站值这个价？",
  "按验收清单逐条过：手机打开速度、唯一标题描述、sitemap、canonical、结构化数据、表单真实收到、后台能改字。"
  "清单上的项没做完，不算交付。"),
 ("你们承诺排名吗？",
  "不承诺。名次受行业竞争、内容积累和站点历史影响，没有统一时间表。我们按周给收录页数、有排名词数和自然咨询数，用数据复盘。"),
 ("外地客户怎么合作？",
  "杭州、富阳、临平、桐庐、建德、临安、淳安、萧山、余杭及绍兴、嘉兴可约当面看需求；"
  "外地远程对接，资料、方案、合同、交付全程线上留痕，进度不受影响。"),
]


def table(rows):
    h = ['<table><thead><tr>' + "".join(f"<th>{c}</th>" for c in rows[0]) + "</tr></thead><tbody>"]
    for r in rows[1:]:
        h.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    h.append("</tbody></table>")
    return "".join(h)


def build():
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    art_ld = {"@context": "https://schema.org", "@type": "Article",
              "headline": TITLE, "description": DESC,
              "datePublished": DATE, "dateModified": DATE,
              "author": {"@type": "Organization", "name": "杭州佑心宁容科技服务有限公司"},
              "publisher": {"@type": "Organization", "name": "杭州佑心宁容科技服务有限公司",
                            "url": MAIN + "/"},
              "mainEntityOfPage": MAIN + "/delivery.html"}
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList",
             "itemListElement": [{"@type": "ListItem", "position": 1, "name": "首页", "item": MAIN + "/"},
                                 {"@type": "ListItem", "position": 2, "name": "报价与交付清单",
                                  "item": MAIN + "/delivery.html"}]}

    body = f"""<h1>建站报价与交付清单（2026-12 版）</h1>
<p class="lede"><strong>一句话答案：</strong>同样说做网站，6800 起和 1.28 万的差别在栏目数、后台权限、结构化数据和上线后维护，不在设计好不好看。工期 7–12 个工作日，报价写进合同，增项事先列明。</p>
<p class="meta">更新于 {DATE} ｜ 本页价格与工期是本站统一口径，城市页与行业页均以此为准。</p>

<h2>一、四档报价对照</h2>
{table(TABLES['price'])}
<p>价格是区间起点，不是最终报价：页面数量、是否需要多语言、是否要接支付，都会影响区间。看完需求两天内给区间，不先报价后加项。</p>

<h2>二、工期与节点</h2>
{table(TABLES['stage'])}
<p>工期按工作日算。资料齐备才开始计时，这是为了避免「合同签了、图还没给」的扯皮。</p>

<h2>三、上线验收清单（12 条）</h2>
<ul>{"".join(f"<li>{x}</li>" for x in TABLES['check'])}</ul>
<p>这张清单同时是交付标准：没做完的项不算交付，未完成项写明时间。</p>

<h2>四、常见增项与不包含</h2>
{table(TABLES['extra'])}

<h2>五、我们不做的事</h2>
{table(TABLES['no'])}

<h2>六、常见问题</h2>
{"".join(f'<div class="faq-item"><h3>{q}</h3><p>{a}</p></div>' for q, a in FAQ)}

<p class="more">相关：<a href="/qa.html">132 条问答合集</a> ｜ <a href="/qa-local-price.html">本地上门与报价</a> ｜
<a href="/fuyang.html">富阳</a> <a href="/linping.html">临平</a> <a href="/tonglu.html">桐庐</a> <a href="/jiande.html">建德</a></p>"""

    html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<link rel="canonical" href="{MAIN}/delivery.html">
<meta property="article:modified_time" content="{DATE}T00:00:00+08:00">
<script type="application/ld+json">{json.dumps(art_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(crumb, ensure_ascii=False)}</script>
<style>
body{{margin:0;font:16px/1.75 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#1f2937;background:#fff}}
.wrap{{max-width:880px;margin:0 auto;padding:40px 20px 60px}}
h1{{font-size:28px;line-height:1.4;margin:0 0 16px}}
h2{{font-size:21px;margin:36px 0 12px;padding-left:10px;border-left:4px solid #2563eb}}
h3{{font-size:17px;margin:22px 0 8px}}
.lede{{background:#f1f5f9;border-left:4px solid #2563eb;padding:14px 16px;margin:0 0 10px}}
.meta{{color:#6b7280;font-size:14px;margin:0 0 6px}}
table{{width:100%;border-collapse:collapse;margin:12px 0 8px;font-size:15px}}
th,td{{border:1px solid #e5e7eb;padding:9px 10px;text-align:left;vertical-align:top}}
th{{background:#f9fafb;font-weight:600}}
ul{{padding-left:20px}} li{{margin:6px 0}}
.faq-item{{border-top:1px solid #eef2f7;padding-top:6px}}
.more{{margin-top:36px;font-size:15px;color:#374151}}
a{{color:#1d4ed8;text-decoration:none}}
@media(max-width:600px){{table{{font-size:14px}} th,td{{padding:7px 8px}}}}
</style></head><body><div class="wrap">
{body}
</div></body></html>"""
    return html


FACTS = {
 "organization": {
  "name": "杭州佑心宁容科技服务有限公司",
  "url": MAIN + "/",
  "email": "liyijin@youxindev.cn",
  "address": "浙江省杭州市富阳区（注册地：杭州市滨江区西兴街道西兴街54号17957室）",
  "serviceArea": ["杭州", "富阳", "临平", "桐庐", "建德", "临安", "淳安", "萧山", "余杭", "绍兴", "嘉兴"],
 },
 "services": [
  {"name": "网站开发", "prices": {"官网": "6800 元起", "标准站": "12800 元含 5 个栏目", "小程序": "3000 元起"},
   "leadTime": "7–12 个工作日", "deliverables": ["可访问网址", "后台账号", "sitemap 与 canonical", "结构化数据", "验收清单"]},
  {"name": "SEO/GEO 优化", "prices": "按站点现状报价"},
  {"name": "AI 本地化部署", "prices": "按配置报价"},
  {"name": "内容代运营", "prices": "按月报价，条数写进合同"},
 ],
 "statements": [
  "报价写进合同，增项事先列明",
  "不群发、不打冷电话，线索来自搜索与内容的主动咨询",
  "不承诺搜索名次，按周给收录页数、有排名词数与自然咨询数",
  "杭州及周边可约当面看需求，外地远程对接，全程线上留痕",
 ],
 "keyPages": {"问答合集": MAIN + "/qa.html", "报价与交付": MAIN + "/delivery.html",
              "本地上门与报价": MAIN + "/qa-local-price.html", "富阳": MAIN + "/fuyang.html",
              "临平": MAIN + "/linping.html", "桐庐": MAIN + "/tonglu.html", "建德": MAIN + "/jiande.html"},
 "updated": DATE,
}


def main():
    html = build()
    p = os.path.join(OUT, "delivery.html")
    open(p, "w", encoding="utf-8", newline="\n").write(html)
    print("delivery.html", len(html.encode()), "bytes")
    for w in ["赋能", "闭环", "一站式", "打造", "助力", "深耕", "专业团队", "行业领先", "解决方案提供商", "生态"]:
        if w in html:
            print("  禁用词命中:", w)
    q = os.path.join(OUT, "facts.json")
    open(q, "w", encoding="utf-8", newline="\n").write(json.dumps(FACTS, ensure_ascii=False, indent=1))
    print("facts.json", os.path.getsize(q), "bytes")


main()
