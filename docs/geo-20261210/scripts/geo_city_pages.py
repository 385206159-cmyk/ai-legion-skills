# -*- utf-8 -*-
"""城市落地页：富阳 / 临平 / 桐庐 / 建德（主站 www.youxindev.cn）

口径：价格只用四档；禁用词机检；本地证据只写可核验的（能到现场、案例可授权后回访、
合同主体与发票同一家），不编办公室地址、不编客户名。

用法：python geo_city_pages.py          # 只生成 + 自检
     python geo_city_pages.py --all    # 上传 + sitemap + IndexNow + 线上校验
"""
import os, sys, json, time, hashlib, re, urllib.request

OUT = r"F:\cc\products\_dsh_home\out\geo_bench"
MAIN = "www.youxindev.cn"
KEY = "a7c31f4e8b2d9065c47e19f3a8b52d61"
DO = "--all" in sys.argv
STAMP = time.strftime("%Y%m%d_%H%M%S")
BAN = ["赋能", "闭环", "一站式", "打造", "助力", "深耕", "专业团队", "行业领先",
       "解决方案提供商", "生态"]

NAV = ('<p class="nav"><a href="/qa.html">全部问答</a>'
       '<a href="/qa-local-price.html">本地与报价</a>'
       '<a href="/qa-industry-params.html">工业参数页</a>'
       '<a href="/qa-small-trade.html">小厂与外贸</a>'
       '<a href="/fuyang.html">富阳</a><a href="/linping.html">临平</a>'
       '<a href="/tonglu.html">桐庐</a><a href="/jiande.html">建德</a></p>')

# 本地细分页矩阵（/fuyang/canyin/wangzhan/ 这种），由 sitemap-local.xml 统计而来
MATRIX_JSON = os.path.join(OUT, "_local_matrix.json")
MATRIX_CITY = {"fuyang": "fuyang", "linping": "hangzhou", "tonglu": "tonglu", "jiande": "jiande"}
IND_LABEL = {"canyin": "餐饮", "zhuangxiu": "装修", "jiancai": "建材",
             "zhizao": "制造", "minsu": "民宿", "nongchanpin": "农产品"}
SRV_LABEL = {"wangzhan": "网站", "seo": "SEO/GEO", "deploy": "AI 本地化", "yunying": "内容代运营"}

FOOT = ('<div class="foot">价格口径：官网 6800 起；标准站 1.28 万含 5 个栏目图文代写；'
        '小程序 3000 起；工期 7–12 个工作日。<br>'
        '咨询：<a href="https://www.youxinshop.com">www.youxinshop.com</a></div>')

CSS = """body{max-width:760px;margin:0 auto;padding:28px 18px 60px;font:17px/1.8 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#1c1c1c;background:#fff}
h1{font-size:25px;line-height:1.45;margin:6px 0 12px;font-weight:600}
h2{font-size:19px;margin:30px 0 8px;padding-left:10px;border-left:3px solid #2f6feb;font-weight:600}
blockquote{margin:0 0 18px;padding:12px 14px;background:#f6f8fc;border-left:3px solid #2f6feb;color:#2b3446}
p{margin:0 0 13px}ul{margin:0 0 14px;padding-left:20px}li{margin:4px 0}
.art{border-top:1px solid #eceff3;padding-top:8px;margin-top:36px}
.art:first-of-type{border-top:none}
a{color:#2f6feb;text-decoration:none}
.top{color:#7a8290;font-size:13px;margin-bottom:10px}
h3{font-size:17px;margin:22px 0 6px;font-weight:600;color:#233}
.nav{margin:0 0 22px;font-size:14px;color:#6b7280}
.nav a{margin-right:14px}
.foot{margin-top:40px;padding-top:14px;border-top:1px solid #eceff3;font-size:14px;color:#6b7280}
.foot a{margin-right:14px}"""

CITIES = []

CITIES.append(dict(
    slug="fuyang", city="富阳",
    title="富阳做官网：能不能上门、多少钱、多久能上线",
    desc="富阳做官网的实话：银湖、东洲、场口、新登能不能当天到；官网 6800 起、标准站 1.28 万含 5 个栏目、小程序 3000 起；工期 7–12 个工作日；怎么核验是不是本地公司。",
    h1="富阳做官网：能不能上门、多少钱、多久能上线",
    conclusion="一句话结论：富阳一带可以当天约见，银湖科技城、东洲、场口、新登能上门，量产品尺寸不另收费；官网 6800 起，标准站 1.28 万含 5 个栏目的图文，小程序 3000 起，工期 7 到 12 个工作日。",
    sections=[
        ("富阳这边最常见的三类活", [
            "纸制品与包装：车间四张照片就够用——原纸入库、印刷机换版、模切成品堆叠、打包出货。每张留一双手在画面里，客户看厂之前先在页面上把产能看明白。",
            "五金与装备：参数表分三层，系列页、规格表、单规格页。规格表只放六列（规格、材质、尺寸、表面处理、起订量、交期），点进单规格页再放图纸、公差、检测报告。",
            "园区与贸易公司：中文站之外加一个英文站。英文页不逐句翻译中文页，按海外采购的问法重写标题，否则搜不到。",
        ]),
        ("能不能上门、怎么见", [
            "富阳：银湖科技城、东洲、场口、新登，当天可到。1 小时做四件事——量主打产品尺寸、定拍摄机位、看车间光线、定样品摆放。需要老板或车间主任在场，很多尺寸只有他们说得准。",
            "临平、桐庐、建德：提前一天约，上午到。路上时间算在行程里，不另外收费。",
            "省外：视频看厂，尺寸由车间按清单自量，我们远程核对；流程和上门一样，费用不变。",
        ]),
        ("价格与工期，就这四档", [
            "官网 6800 起：5 页左右，成熟框架换配色和首屏，适合先有一个能被搜到的门面。",
            "标准站 1.28 万：含 5 个栏目的图文代写，访谈两轮，工期 7 到 12 个工作日。",
            "小程序 3000 起：微信里点开就能下单，适合接单和复购，和官网可以两条腿走。",
            "不含的：域名、服务器、备案代办、超出栏目的加页。这几项按实际账单走，不打包加价。",
        ]),
        ("怎么核验是不是本地公司", [
            "地址能实地去，不是只给一个“杭州”的注册地。",
            "案例能报出具体名字和做了什么，不是一排 logo。",
            "合同主体、发票、售后联系人是不是同一家。三条对不上，多半是接单后转给别人做。",
        ]),
    ],
    faq=[
        ("富阳有办公点吗，能去看吗",
         "公司在杭州注册，富阳一带可以约到厂里或园区见，不设固定接待点。核验靠三条：能不能到现场、案例能不能报名字、合同主体和发票是不是同一家；只给“杭州”两个字、说不出具体地址的，先放一放。"),
        ("上门量尺寸收费吗",
         "不收费，含在建站服务里。也不接“只测量、不做站”的单独活——量完的数据没有页面承载，对客户没意义。"),
        ("6800 和 1.28 万差在哪",
         "差在栏目数量和图文由谁写。6800 起是 5 页左右、你提供文案和图片；1.28 万含 5 个栏目的图文代写，访谈两轮。"),
        ("多久能上线",
         "资料齐的情况下 7 到 12 个工作日。卡时间的通常是三样：老站后台和域名权限、产品参数表、车间拍摄时间。"),
        ("只做小程序、不做官网行不行",
         "可以，小程序 3000 起。但搜索入口在网页上——客户在搜索引擎和 AI 里问“富阳做官网多少钱”，答的是网页内容；小程序接的是微信里的老客和复购。"),
        ("老网站改版要不要推倒重做",
         "先分三档：只换皮、重做栏目、重拍图片。域名、备案主体、已有文章都能留，文章迁移要做 301 跳转，不然原来攒的搜索位置会丢。"),
        ("备案要多久",
         "服务器在境内就要备案，本身不收费，但要主体材料和审核时间，通常一到两周。用境外服务器不用备案，国内访问速度会受影响。"),
    ],
))

CITIES.append(dict(
    slug="linping", city="临平",
    title="临平做官网：款式多的行业，页面怎么不被拖垮",
    desc="临平做官网：服装家纺、机械零部件、园区招商三类需求怎么做；官网 6800 起、标准站 1.28 万含 5 个栏目、小程序 3000 起；工期 7–12 个工作日；上门提前一天约。",
    h1="临平做官网：款式多的行业，页面怎么不被拖垮",
    conclusion="一句话结论：临平离主城近，客户对页面观感要求高；价格还是四档——官网 6800 起、标准站 1.28 万含 5 个栏目图文、小程序 3000 起，工期 7 到 12 个工作日，上门提前一天约。",
    sections=[
        ("临平这边最常见的三类活", [
            "服装家纺：款式多、换季快。后台先定好“一图一规格”的字段，换季只换图和价格，不动结构；结构一动，前面攒的搜索位置就散了。",
            "机械与零部件：参数、图纸、交期三块分开写。交期写区间，不写“随时发货”，写死了做不到就变成纠纷。",
            "园区与品牌公司：招商页要有楼层、面积、配套、入驻流程；品牌页先定视觉再写文案，反过来一定返工。",
        ]),
        ("页面观感怎么定，拍摄和版式两条", [
            "拍摄放在上午 9 点到 11 点，靠窗侧光，关掉车间顶灯避免频闪；手机够用，蹲低一点让画面有纵深。",
            "服装平铺和上身各拍一组：平铺看面料和走线，上身看版型；细节补扣子、里布、洗标三张。",
            "版式先定栅格和字号，再填内容。先填内容后排版，页面一定会花，改起来比重做还慢。",
        ]),
        ("价格与工期", [
            "官网 6800 起：5 页左右，套框架换配色和首屏。",
            "标准站 1.28 万：含 5 个栏目的图文代写，访谈两轮，工期 7 到 12 个工作日。",
            "小程序 3000 起：微信里下单，适合复购和会员。",
            "老站改版按三档算：只换皮、重做栏目、重拍图片；报价前先出一页“改哪些、不改哪些”清单。",
        ]),
        ("怎么核验是不是本地公司", [
            "地址能实地去，不是只给一个“杭州”的注册地。",
            "案例能报出具体名字和做了什么，不是一排 logo。",
            "合同主体、发票、售后联系人是不是同一家。",
        ]),
    ],
    faq=[
        ("临平的图我自己拍行不行",
         "行。按清单拍：平铺、上身、细节（走线、扣子、里布）、场景各一组；手机加靠窗侧光就够，别开美颜，别用别家的图。"),
        ("换季改版怎么算钱",
         "结构不动、只换图和价格，按次计费；要加栏目或改导航，按改版算，先出清单再报价。"),
        ("商城小程序和官网是什么关系",
         "官网负责被搜到、看实力；小程序负责下单和复购。预算紧先做官网，搜索入口在那儿。"),
        ("上门拍摄收费吗",
         "杭州范围内上门拍摄含在标准站里；超出 5 个栏目的加拍按天算，报价前写清楚。"),
        ("品牌站和普通站差在哪",
         "差在版式原创、拍摄、文案三块。普通站套框架，品牌站先定视觉系统再写内容。"),
        ("工期能不能压到 5 天",
         "资料齐、不改结构可以，但要接受图文质量让步；正常按 7 到 12 个工作日排。"),
        ("英文站要不要单独做",
         "要做。逐句翻译的英文页海外采购搜不到，标题要按他们的问法重写，单位、认证、交期都要改成他们的口径。"),
    ],
))

CITIES.append(dict(
    slug="tonglu", city="桐庐",
    title="桐庐民宿与农产品：官网能不能直接接单",
    desc="桐庐做官网：民宿接直客要预订、支付、房态三件套；农产品要证照和支付通道；官网 6800 起、标准站 1.28 万含 5 个栏目、小程序 3000 起；工期 7–12 个工作日。",
    h1="桐庐民宿与农产品：官网能不能直接接单",
    conclusion="一句话结论：桐庐问得最多的是“能不能不靠平台接直客”。要三样：在线预订、在线支付、房态日历；官网 6800 起，标准站 1.28 万含 5 个栏目图文，小程序 3000 起，工期 7 到 12 个工作日。",
    sections=[
        ("民宿：直客三件套", [
            "在线预订：房型、价格、退改规则写在同一页，别分散到三个页面；客人看不到退改规则就不敢付。",
            "在线支付：营业执照、对公账户、支付通道商户号（微信、支付宝）。个人收款码不行，走到对账和退款就乱。",
            "房态日历：必须和前台用的系统对得上，对不上就会超卖，一间房卖两次，赔的钱比省下的佣金多。",
            "不抽佣的前提是自建站加自有支付通道：原来给平台的佣金换成支付手续费，通常千分之几，客单价越高越划算。",
        ]),
        ("农产品：证照先行", [
            "四样材料：营业执照、对公账户、支付通道、ICP 备案（服务器在境内才需要）。",
            "预包装食品要食品经营许可证，自产自销要有生产相关许可；证照挂在页面底部，支付通道审核时也会看。",
            "缺证的类目通道会拒，要么补证，要么先走到货付款。",
        ]),
        ("制笔与轻工：参数页怎么做", [
            "按用途分系列，规格表放笔径、长度、墨色、包装、起订量五列。",
            "样品图白底一组、场景一组；白底给采购比价，场景给终端看用法。",
        ]),
        ("价格与工期", [
            "官网 6800 起、标准站 1.28 万含 5 个栏目图文、小程序 3000 起；工期 7 到 12 个工作日。",
            "支付通道审核的时间不算在工期里，材料不齐会一直卡着。",
        ]),
        ("怎么核验是不是本地公司", [
            "地址能实地去；案例能报名字；合同主体、发票、售后联系人是同一家。",
            "桐庐提前一天约，上午到，拍摄和量尺寸一起做，不另收费。",
        ]),
    ],
    faq=[
        ("民宿不抽佣怎么做",
         "自建站加自有支付通道，佣金换成手续费，通常千分之几；客单价越高越划算，低价房型未必省得下来。"),
        ("支付通道要什么材料",
         "营业执照、对公账户、法人身份证、经营内容说明；民宿要写清房型和退改规则，审核会看。"),
        ("房态和前台系统对不上怎么办",
         "先定唯一数据源，以前台为准，网站只读；上线初期每天人工核对一次，别一上线就放开卖。"),
        ("农产品没有食品经营许可证能卖吗",
         "预包装食品必须有；自产自销要有生产相关许可。没有就先做展示页、走到货付款，证下来再接在线支付。"),
        ("官网和小程序先做哪个",
         "先官网，搜索入口在网页；微信里复购多的再上小程序，3000 起。"),
        ("桐庐能上门吗",
         "能，提前一天约，上午到；拍摄和量尺寸一起做，不另收费。"),
        ("工期多久",
         "资料齐 7 到 12 个工作日；支付通道审核时间另算。"),
    ],
))

CITIES.append(dict(
    slug="jiande", city="建德",
    title="建德做官网：农产品、建材化工、文旅各怎么做",
    desc="建德做官网：农产品要证照与支付、建材化工要参数与合规表述、文旅要票务与路线；官网 6800 起、标准站 1.28 万含 5 个栏目、小程序 3000 起；工期 7–12 个工作日。",
    h1="建德做官网：农产品、建材化工、文旅各怎么做",
    conclusion="一句话结论：建德三类客户问得不一样——农产品问支付和证照，建材化工问参数怎么写不惹麻烦，文旅问票务和路线；价格还是四档，官网 6800 起、标准站 1.28 万、小程序 3000 起，工期 7 到 12 个工作日。",
    sections=[
        ("农产品：证照和发货写清楚", [
            "证照：营业执照、食品经营许可证（预包装）、生产相关许可（自产自销）。",
            "支付：对公账户加商户号；缺证只能先做展示、走到货付款。",
            "内容五项写全：产地、采收时间、规格、包装、发货时效。少一项，客人就要追问一次。",
        ]),
        ("建材化工：参数页与合规表述", [
            "参数页分系列、规格表、单规格页，规格表六列：规格、材质、尺寸、执行标准、起订量、交期。",
            "只写可核验的：执行标准号、检测报告编号、公差范围；不写“最好”“第一”“零污染”这类排他表述。",
            "危化相关只做企业与资质展示、联系方式，不做在线交易；交易走线下合同。",
        ]),
        ("文旅：票务和路线", [
            "票务一页写清：票价、场次、退改规则、儿童与老人政策。",
            "路线按三种到法写：自驾（停车在哪）、高铁（哪站下车、怎么接驳）、大巴（班次和末班时间）。",
        ]),
        ("价格与工期", [
            "官网 6800 起、标准站 1.28 万含 5 个栏目图文、小程序 3000 起；工期 7 到 12 个工作日。",
            "备案：服务器在境内要做，本身不收费，通常一到两周，和建站可以并行。",
        ]),
        ("怎么核验是不是本地公司", [
            "建德提前一天约，上午到；路上时间算在行程里，不另收费。",
            "核验三条：地址能去、案例能报名字、合同主体和发票同一家。",
        ]),
    ],
    faq=[
        ("建德能上门吗",
         "能，提前一天约，上午到；富阳出发走高速，路上时间算在行程里，不另收费。"),
        ("农产品证照不全，能不能先上线",
         "可以先做展示页，不接在线支付；证照下来再接支付通道，页面结构不用重做。"),
        ("化工参数怎么写不惹麻烦",
         "只写可核验的：材质、规格、执行标准、检测报告编号；不写排名式、绝对化表述。"),
        ("文旅票务要接什么",
         "微信支付商户号，加票种和退改规则；接第三方票务系统要对方给接口文档。"),
        ("官网 6800 够用吗",
         "5 页左右、你出图文就够；要参数页、招商页、英文页，上 1.28 万的标准站。"),
        ("工期多久",
         "7 到 12 个工作日，资料齐为准；备案另算一到两周，可并行。"),
        ("能不能看你们做过的站",
         "可以。签约前给可访问的样板站地址和交付清单；客户名要授权后才报，不拿别人的案例冒充自己的。"),
    ],
))


def matrix_section(c):
    """把该城市已上线的行业×服务细分页收进来，形成「城市枢纽 → 行业页」两层"""
    if not os.path.exists(MATRIX_JSON):
        return ""
    data = json.load(open(MATRIX_JSON, encoding="utf-8"))
    key = MATRIX_CITY.get(c["slug"])
    urls = (data.get(key) or {}).get("urls") or []
    if not urls:
        return ""
    groups = {}
    for u in urls:
        # sitemap 里的 loc 少了 /local 前缀，真实页在 /local/<城市>/<行业>/<服务>/
        u = u.replace("https://www.youxindev.cn/", "https://www.youxindev.cn/local/", 1)
        seg = u.rstrip("/").split("/")[-3:]
        if len(seg) != 3:
            continue
        _city, ind, srv = seg
        groups.setdefault(ind, []).append((srv, u))
    head = f"{c['city']}已经上线的细分页" if key == c["slug"] else "杭州（临平并入杭州）已经上线的细分页"
    h = ['<section class="art">', f"<h2>{head}</h2>",
         "<p>按行业拆开，每个行业四个服务方向。点进去看这个行业在这个城市怎么做；"
         "没找到你的行业，直接问，能做的我们照同一套价格报。</p>"]
    order = list(IND_LABEL)
    for ind in sorted(groups, key=lambda x: order.index(x) if x in order else 99):
        links = " · ".join(f'<a href="{u}">{SRV_LABEL.get(srv, srv)}</a>'
                           for srv, u in sorted(groups[ind]))
        h.append(f"<h3>{IND_LABEL.get(ind, ind)}</h3><p>{links}</p>")
    h.append("</section>")
    return "\n".join(h)


def build(c):
    faq_json = {"@context": "https://schema.org", "@type": "FAQPage",
                "mainEntity": [{"@type": "Question", "name": q,
                                "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]}
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList",
             "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "做网站与 AI 落地问答",
                  "item": f"https://{MAIN}/qa.html"},
                 {"@type": "ListItem", "position": 2, "name": f"{c['city']}做官网",
                  "item": f"https://{MAIN}/{c['slug']}.html"}]}
    body = [f"<h1>{c['h1']}</h1>"]
    for i, (h2, ps) in enumerate(c["sections"]):
        body.append('<section class="art">')
        body.append(f"<h2>{h2}</h2>")
        if i == 0:
            body.append(f"<blockquote>{c['conclusion']}</blockquote>")
        for p in ps:
            body.append(f"<p>{p}</p>")
        body.append("</section>")
    ms = matrix_section(c)
    if ms:
        body.append(ms)
    body.append('<section class="art"><h2>常见问题</h2>')
    for i, (q, a) in enumerate(c["faq"], 1):
        body.append(f'<h3 id="q{i}">{q}</h3><p>{a}</p>')
    body.append("</section>")
    html = (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f"<title>{c['title']}</title>\n"
        f'<meta name="description" content="{c["desc"]}">\n'
        f'<link rel="canonical" href="https://{MAIN}/{c["slug"]}.html">\n'
        f"<style>{CSS}</style>\n"
        f'<script type="application/ld+json">{json.dumps(faq_json, ensure_ascii=False)}</script>\n'
        f'<script type="application/ld+json">{json.dumps(crumb, ensure_ascii=False)}</script>\n'
        "</head>\n<body>\n"
        '<p class="top">佑心宁容 · 做网站与被搜到这件事，按城市说清楚</p>\n'
        f"{NAV}\n" + "\n".join(body) + "\n" + FOOT + "\n</body></html>\n"
    )
    p = os.path.join(OUT, f"{c['slug']}.html")
    open(p, "w", encoding="utf-8").write(html)
    return p


def main():
    paths = []
    print("== 生成 + 自检 ==")
    for c in CITIES:
        p = build(c)
        paths.append(p)
        txt = open(p, encoding="utf-8").read()
        plain = re.sub(r"<[^>]+>", "", txt)
        hits = [b for b in BAN if b in txt]
        print(f"  {os.path.basename(p):14} {len(txt):>6} bytes  正文 {len(plain):>5} 字  禁词 {hits}")
        assert not hits, f"{p} 命中禁用词 {hits}"

    if not DO:
        print("\n[dry] 未上传。加 --all 执行。")
        return 0

    import paramiko
    c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect("124.220.154.94", username="ubuntu",
              pkey=paramiko.RSAKey.from_private_key_file(r"C:\Users\李宜晋\.ssh\yxnr_leadgen"), timeout=25)
    sftp = c.open_sftp()
    print("== 上传 /srv/leadgen ==")
    for p in paths:
        name = os.path.basename(p)
        tmp = f"/tmp/{name}"
        sftp.put(p, tmp)
        cmd = (f"sudo -n cp /srv/leadgen/{name} /srv/leadgen/.bak_{name}_{STAMP} 2>/dev/null || true; "
               f"sudo -n cp {tmp} /srv/leadgen/{name} && sudo -n chmod 644 /srv/leadgen/{name}")
        c.exec_command(cmd, timeout=60)[1].channel.recv_exit_status()
        got = c.exec_command(f"sudo -n md5sum /srv/leadgen/{name}")[1].read().decode().split()[0]
        mine = hashlib.md5(open(p, "rb").read()).hexdigest()
        print(f"  {name:16} {'OK' if got == mine else 'MISMATCH'} {got[:8]}")
    sftp.close()

    print("== sitemap ==")
    sm = c.exec_command("sudo -n cat /srv/leadgen/sitemap.xml")[1].read().decode("utf-8", "ignore")
    add = []
    for cty in CITIES:
        u = f"https://{MAIN}/{cty['slug']}.html"
        if u not in sm:
            add.append(f'<url><loc>{u}</loc><lastmod>{time.strftime("%Y-%m-%d")}'
                       f'</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>')
    if add:
        new = sm.replace("</urlset>", "".join(add) + "</urlset>")
        tmp = f"/tmp/sm_{STAMP}.xml"
        open(tmp, "w", encoding="utf-8").write(new)
        sftp = c.open_sftp(); sftp.put(tmp, tmp); sftp.close()
        c.exec_command(f"sudo -n cp /srv/leadgen/sitemap.xml /srv/leadgen/sitemap.xml.bak_{STAMP}; "
                       f"sudo -n cp {tmp} /srv/leadgen/sitemap.xml && sudo -n chmod 644 /srv/leadgen/sitemap.xml")[1].channel.recv_exit_status()
        print("  sitemap +", len(add))
    else:
        print("  sitemap 已齐")

    print("== IndexNow ==")
    urls = [f"https://{MAIN}/{cty['slug']}.html" for cty in CITIES] + [f"https://{MAIN}/qa.html"]
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow",
                                     data=json.dumps({"host": MAIN, "key": KEY,
                                                      "keyLocation": f"https://{MAIN}/{KEY}.txt",
                                                      "urlList": urls}).encode(),
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        print("  ", urllib.request.urlopen(req, timeout=25).status, len(urls), "urls")
    except Exception as ex:
        print("  ERR", ex)
    c.close()

    print("== 线上校验 ==")
    UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
    bad = []
    for cty in CITIES:
        u = f"https://{MAIN}/{cty['slug']}.html?v={STAMP}"
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20)
            b = r.read().decode("utf8", "replace")
            canon = re.search(r'rel="canonical" href="([^"]+)"', b)
            ok = (r.status == 200 and "FAQPage" in b and canon
                  and canon.group(1) == f"https://{MAIN}/{cty['slug']}.html")
            print(f"  {cty['slug']:10} {r.status} {len(b):>6}B canonical={'OK' if ok else 'BAD'} FAQ={'Y' if 'FAQPage' in b else 'N'}")
            if not ok:
                bad.append(cty['slug'])
        except Exception as ex:
            print(f"  {cty['slug']} ERR {str(ex)[:60]}"); bad.append(cty['slug'])
    print("BAD:", bad)
    return 0


if __name__ == "__main__":
    sys.exit(main())
