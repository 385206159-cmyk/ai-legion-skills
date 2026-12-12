# -*- utf-8 -*-
"""城市 × 动作 长尾页（富阳/临平/桐庐/建德 × 上门量尺寸 / 现场看厂 / 来厂路线）

口径：价格只用四档；禁用词机检；本地信息只写可核验的（能到、多久到、看什么、怎么算钱）。
用法：python geo_action_pages.py [--all]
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
       '<a href="/delivery.html">报价与交付清单</a>'
       '<a href="/fuyang.html">富阳</a><a href="/linping.html">临平</a>'
       '<a href="/tonglu.html">桐庐</a><a href="/jiande.html">建德</a></p>')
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

CITY = {
    "fuyang": dict(name="富阳", hub="/fuyang.html",
                   area="银湖科技城、东洲、场口、新登、鹿山", drive="从杭州主城走杭富路或地铁 6 号线转公交，40 到 60 分钟",
                   inds="纸制品与包装、五金装备、园区贸易"),
    "linping": dict(name="临平", hub="/linping.html",
                   area="临平新城、塘栖、崇贤、运河", drive="地铁 9 号线到临平，或走秋石高架，主城过去 30 到 45 分钟",
                   inds="服装家纺、机械零部件、园区招商"),
    "tonglu": dict(name="桐庐", hub="/tonglu.html",
                   area="县城、富春江镇、分水、横村", drive="杭新景高速桐庐出口下，主城过去 70 到 90 分钟",
                   inds="民宿文旅、制笔轻工、农产品"),
    "jiande": dict(name="建德", hub="/jiande.html",
                   area="新安江、梅城、寿昌、乾潭", drive="杭新景高速建德出口下，主城过去 100 到 120 分钟",
                   inds="农产品、建材化工、文旅"),
}

ACT = {
    "shangmen": dict(
        path="-shangmen-liangchicun.html",
        title="{city}做官网上门量尺寸：收不收费、量什么、多久到",
        desc="{city}做官网上门量尺寸的实话：{area}当天或次日可到，量主打产品尺寸不另收费，量完给一页尺寸与拍摄清单；官网 6800 起、标准站 1.28 万含 5 个栏目、小程序 3000 起，工期 7–12 个工作日。",
        h1="{city}做官网上门量尺寸：收不收费、量什么、多久到",
        conclusion="一句话结论：{city}一带上门量尺寸不另收费，含在建站服务里；{area}当天或次日可到；量的不是“感觉”，是主打产品的实际尺寸、拍摄机位、车间光线和样品摆放四件事。",
        secs=[("到得了，也知道多久到",
               ["{city}：{area}，{drive}。约上午 9 点到 11 点，这个时段车间光线最稳，拍出来的图不用二次修。",
                "临平、桐庐、建德方向提前一天约，上午到，路上时间算在行程里，不另外收费。",
                "省外不过来：给一份自量清单（量哪几个规格、量哪三处、手机怎么拍），远程核对，流程一样，费用不变。"]),
              ("量四件事，量完给一页清单",
               ["产品尺寸：主打 3 到 5 个规格，量长宽高、接口位置、螺纹或卡扣位置；只量爆款，不量全部，量全了也用不上。",
                "拍摄机位：车间拍设备、拍工艺关键工序、拍成品堆叠；每个机位定高度和角度，现场用手机试拍一张确认。",
                "车间光线：顶灯频闪会让照片一半发绿，现场关顶灯、用侧窗光试一张，确定后期要不要补光。",
                "样品摆放：成品怎么摆能拍出层次，白色和金属件要分开摆，混在一起拍出来发灰。"]),
              ("收费与边界",
               ["上门量尺寸不单独收费，含在建站服务里。",
                "不接“只测量、不做站”的单：量完的数据没有页面承载，对客户没有用。",
                "超出 5 个栏目的加拍按天算，报价前写清楚，不做到一半加钱。"]),
              ("量完以后多久上线",
               ["资料齐的情况下 7 到 12 个工作日。",
                "卡时间的通常是三样：老站后台和域名权限、产品参数表、车间拍摄时间。这三样提前一周准备好，工期就能压住。",
                "四档价格：官网 6800 起、标准站 1.28 万含 5 个栏目图文、小程序 3000 起。"]),
              ],
        faq=[("{city}上门量尺寸收费吗", "不收费，含在建站服务里。也不接只测量不做站的单独活。"),
             ("多久能到", "{city}{area}当天或次日可到，约上午 9 点到 11 点；其他区县提前一天约。"),
             ("要准备什么", "主打产品的 3 到 5 个规格实物、车间可拍摄的时间段、老板或车间主任在场半小时——很多尺寸只有他们说得准。"),
             ("量的数据给不给我", "给。量完当天出一页清单：尺寸、机位、光线结论、样品摆法，可以直接拿去给别家报价用。"),
             ("只做小程序要不要量", "不用上门量产品尺寸，但需要一次线上需求确认；小程序 3000 起。")],
    ),
    "kanchang": dict(
        path="-xianchang-kanchang.html",
        title="{city}官网拍摄：现场看厂拍什么、怎么拍才像真实工厂",
        desc="{city}工厂官网拍摄清单：设备、关键工序、成品、出货四个机位怎么定；{area}可上门拍，含在标准站里；官网 6800 起、标准站 1.28 万、小程序 3000 起，工期 7–12 个工作日。",
        h1="{city}官网拍摄：现场看厂拍什么、怎么拍才像真实工厂",
        conclusion="一句话结论：工厂站的图不是拍好看，是拍“能证明你能做”——设备型号看得清、关键工序有人有手、成品堆得起来、出货有车有单。{city}{area}可上门拍，含在标准站里。",
        secs=[("四个机位，一个都不能少",
               ["设备：拍铭牌和加工面，型号要能看清；只拍整机远景，客户判断不了你的精度。",
                "关键工序：人在操作、手在工件上；空机器的照片，客户会怀疑是别人的车间。",
                "成品：堆叠或码垛，能看出批量和一致性；一件样品摆拍证明不了产能。",
                "出货：装车、打包、贴标，配一张出货单（金额可遮）；这一张最能打消“是不是贸易商”的疑问。"]),
              ("{city}的产业特点，拍法不一样",
               ["{inds}这三类是我们在这边做得最多的。",
                "纸制品与包装：原纸入库、印刷换版、模切、打包四张，颜色一致性靠同批成品摆一起拍。",
                "五金装备：设备铭牌、加工面、检测（卡尺或三坐标）、成品堆叠；参数表配图，别只放文字。",
                "服装家纺：平铺看面料走线、上身看版型、细节补扣子里布洗标；换季只换图和价格，不动结构。"]),
              ("怎么拍，手机就够",
               ["上午 9 点到 11 点，靠窗侧光，关顶灯避免频闪。",
                "蹲低一点让画面有纵深；工件放画面下三分之一，留出背景。",
                "不开美颜、不加滤镜、不用别家的图；一次拍够，二次补拍成本比第一次高。"]),
              ("收费与工期",
               ["杭州范围内上门拍摄含在标准站（1.28 万）里；官网 6800 起不含上门拍摄，可用你现有照片。",
                "小程序 3000 起；工期 7 到 12 个工作日。",
                "超出 5 个栏目的加拍按天算，报价前写清楚。"]),
              ],
        faq=[("拍摄收费吗", "杭州范围内含在标准站 1.28 万里；6800 起的官网不含上门拍摄，用你现有照片也可以。"),
             ("要拍多久", "一个车间 1.5 到 2 小时，四个机位拍完；多车间按半天算。"),
             ("能不能用我们以前拍的图", "能，但要有设备铭牌和人在操作的画面；纯产品白底图撑不起工厂站的信任。"),
             ("{city}能来拍吗", "能。{area}当天或次日到，提前一天约上午。"),
             ("拍完多久上线", "资料齐 7 到 12 个工作日。")],
    ),
    "luxian": dict(
        path="-laichang-luxian.html",
        title="{city}来厂路线怎么写：自驾、高铁、大巴三种到法都要给",
        desc="{city}官网“来厂路线”页怎么写：自驾停车、高铁下车接驳、大巴班次末班时间三件事；{drive}；官网 6800 起、标准站 1.28 万、小程序 3000 起，工期 7–12 个工作日。",
        h1="{city}来厂路线怎么写：自驾、高铁、大巴三种到法都要给",
        conclusion="一句话结论：来厂路线页不是写个地址加个地图就完事，要按三种到法写清楚——自驾停哪、高铁哪站下车怎么接、大巴几点的末班；写不清，客户就不来。",
        secs=[("自驾：停哪、进门找谁",
               ["写清高速哪个出口下、园区或厂区门牌、货车和轿车是不是同一个门。",
                "停车位写数量，货车能不能进、能不能掉头单独写一句。",
                "进门找谁：写姓氏和岗位（“找门卫登记，联系王厂长”），不写手机号文本。"]),
              ("高铁与地铁：哪站下、怎么接",
               ["{city}方向：{drive}。",
                "写清最近的高铁站或地铁站名，出站后打车多少分钟、大概多少钱，或者有没有厂车接。",
                "接站要写提前多久告知，别写“随时接”，做不到就是失信。"]),
              ("大巴与末班：最容易被忽略的一条",
               ["长途大巴写班次区间和末班时间；客户赶不上末班，行程就废了。",
                "县城到厂区的中转写一段：哪个车站、坐几路、几站下。",
                "附近住宿写两三家真实酒店名和大致价位，帮客户省一次搜索。"]),
              ("这一页对搜索和 AI 有什么用",
               ["「{city} 某某厂 怎么走」「{city} 工厂 参观 路线」这类问法，答的就是这一页。",
                "页面里带上{inds}这些本地词，比只写公司名更容易被搜到。",
                "来厂路线页做好，客户敢直接订票来看厂——这是工厂站最实在的转化动作。"]),
              ],
        faq=[("路线页要放地图吗", "放，但地图只是辅助；三种到法的文字说明比地图更重要，很多人是在手机上看文字规划行程。"),
             ("{city}怎么过来", "{drive}。具体出口、站点和接站方式写在页面上，签约客户我们会再发一份带定位的行程。"),
             ("能安排接站吗", "提前一天告知可以；临时接站不保证，写清楚比承诺了做不到好。"),
             ("附近有住宿推荐吗", "页面写两三家真实酒店和价位，不写“环境优美”这种话。"),
             ("工期和价格", "官网 6800 起、标准站 1.28 万含 5 个栏目图文、小程序 3000 起，工期 7 到 12 个工作日。")],
    ),
}


def build(ck, ak):
    city, act = CITY[ck], ACT[ak]
    safe = dict(city); safe["city"] = city["name"]
    fmt = lambda s: s.format(**safe) if "{" in s else s
    slug = ck + act["path"]                       # fuyang-shangmen-liangchicun.html
    url = f"https://{MAIN}/{slug}"
    faq = [(fmt(q), fmt(a)) for q, a in act["faq"]]
    faq_json = {"@context": "https://schema.org", "@type": "FAQPage",
                "mainEntity": [{"@type": "Question", "name": q,
                                "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList",
             "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "做网站与 AI 落地问答",
                  "item": f"https://{MAIN}/qa.html"},
                 {"@type": "ListItem", "position": 2, "name": f"{city['name']}做官网",
                  "item": f"https://{MAIN}{city['hub']}"},
                 {"@type": "ListItem", "position": 3, "name": fmt(act["h1"]), "item": url}]}
    body = [f"<h1>{fmt(act['h1'])}</h1>"]
    for i, (h2, ps) in enumerate(act["secs"]):
        body += ['<section class="art">', f"<h2>{fmt(h2)}</h2>"]
        if i == 0:
            body.append(f"<blockquote>{fmt(act['conclusion'])}</blockquote>")
        body += [f"<p>{fmt(p)}</p>" for p in ps]
        body.append("</section>")
    body.append('<section class="art"><h2>常见问题</h2>')
    for i, (q, a) in enumerate(faq, 1):
        body.append(f'<h3 id="q{i}">{q}</h3><p>{a}</p>')
    body.append("</section>")
    html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f"<title>{fmt(act['title'])}</title>\n"
            f'<meta name="description" content="{fmt(act["desc"])}">\n'
            f'<link rel="canonical" href="{url}">\n'
            f"<style>{CSS}</style>\n"
            f'<script type="application/ld+json">{json.dumps(faq_json, ensure_ascii=False)}</script>\n'
            f'<script type="application/ld+json">{json.dumps(crumb, ensure_ascii=False)}</script>\n'
            "</head>\n<body>\n"
            '<p class="top">佑心宁容 · 做网站与被搜到这件事，按城市和动作说清楚</p>\n'
            f"{NAV}\n" + "\n".join(body) + "\n" + FOOT + "\n</body></html>\n")
    p = os.path.join(OUT, slug)
    open(p, "w", encoding="utf-8").write(html)
    return p, url


def main():
    pages = []
    print("== 生成 + 自检 ==")
    for ck in CITY:
        for ak in ACT:
            p, url = build(ck, ak)
            pages.append((p, url))
            txt = open(p, encoding="utf-8").read()
            plain = re.sub(r"<[^>]+>", "", txt)
            hits = [b for b in BAN if b in txt]
            print(f"  {os.path.basename(p):34} {len(txt):>6}B 正文 {len(plain):>5}字 禁词 {hits}")
            assert not hits, f"{p} 命中禁用词 {hits}"
    if not DO:
        print("\n[dry] 未上传。加 --all 执行。")
        return 0

    import paramiko
    c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect("124.220.154.94", username="ubuntu",
              pkey=paramiko.RSAKey.from_private_key_file(r"C:\Users\李宜晋\.ssh\yxnr_leadgen"), timeout=25)
    sftp = c.open_sftp()
    for p, url in pages:
        name = os.path.basename(p); tmp = f"/tmp/{name}"
        sftp.put(p, tmp)
        c.exec_command(f"sudo -n cp {tmp} /srv/leadgen/{name} && sudo -n chmod 644 /srv/leadgen/{name}",
                       timeout=60)[1].channel.recv_exit_status()
        got = c.exec_command(f"sudo -n md5sum /srv/leadgen/{name}")[1].read().decode().split()[0]
        mine = hashlib.md5(open(p, "rb").read()).hexdigest()
        print(f"  {name:34} {'OK' if got == mine else 'MISMATCH'} {got[:8]}")
    sftp.close()

    sm = c.exec_command("sudo -n cat /srv/leadgen/sitemap.xml")[1].read().decode("utf-8", "ignore")
    add = []
    for _, url in pages:
        if url not in sm:
            add.append(f'<url><loc>{url}</loc><lastmod>{time.strftime("%Y-%m-%d")}'
                       f'</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>')
    if add:
        new = sm.replace("</urlset>", "".join(add) + "</urlset>")
        tmp = f"/tmp/sm_act_{STAMP}.xml"
        open(tmp, "w", encoding="utf-8").write(new)
        s2 = c.open_sftp(); s2.put(tmp, tmp); s2.close()
        c.exec_command(f"sudo -n cp /srv/leadgen/sitemap.xml /srv/leadgen/sitemap.xml.bak_{STAMP}; "
                       f"sudo -n cp {tmp} /srv/leadgen/sitemap.xml && sudo -n chmod 644 /srv/leadgen/sitemap.xml")[1].channel.recv_exit_status()
        print("  sitemap +", len(add))
    c.close()

    urls = [u for _, u in pages]
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow",
                                     data=json.dumps({"host": MAIN, "key": KEY,
                                                      "keyLocation": f"https://{MAIN}/{KEY}.txt",
                                                      "urlList": urls}).encode(),
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        print("  IndexNow", urllib.request.urlopen(req, timeout=25).status, len(urls), "urls")
    except Exception as ex:
        print("  IndexNow ERR", ex)

    print("== 线上校验 ==")
    UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
    bad = []
    for _, url in pages:
        try:
            r = urllib.request.urlopen(urllib.request.Request(url + f"?v={STAMP}", headers=UA), timeout=20)
            b = r.read().decode("utf8", "replace")
            canon = re.search(r'rel="canonical" href="([^"]+)"', b)
            ok = r.status == 200 and "FAQPage" in b and canon and canon.group(1) == url
            print(f"  {url.split('/')[-1]:34} {r.status} {len(b):>6}B canonical={'OK' if ok else 'BAD'}")
            if not ok:
                bad.append(url)
        except Exception as ex:
            print(f"  {url} ERR {str(ex)[:60]}"); bad.append(url)
    print("BAD:", bad)
    return 0


if __name__ == "__main__":
    sys.exit(main())
