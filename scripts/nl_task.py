# -*- utf-8 -*-
"""nl_task.py —— 一句话说需求 → 行业包（工作台的自然语言入口）。

输入：'帮我找需要买家具的人' / '帮我找家居门店老板' / '富阳做餐饮的没生意的店'
输出：{pack_id, industry, side, keywords, note} + 必要时落一个行业包 JSON
依据：docs/18 实测 —— 买家端口径（买家具的人）在抖音评论区产出极低，商家端口径才是我们能承接的；
      所以默认归到商家端，买家端口径只在明确要求时使用，并在 note 里说明。
"""
import json
import os
import re

PACKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "industry_packs")

INDUSTRIES = [
    ("jiaju", "家居/家具", "家具|家居|全屋定制|橱柜|衣柜|沙发|床垫|软装|建材|装修|板材|岩板|茶几|餐桌", "家具"),
    ("canyin", "餐饮", "餐饮|饭店|餐厅|火锅|奶茶|小吃|外卖|面馆|烧烤|烘焙", "餐饮"),
    ("meiye", "美业", "美业|美容|美发|美甲|医美|皮肤|祛痘|纹绣|养生", "美容"),
    ("jiaoyu", "教育", "教育|培训|辅导|早教|留学|课程|招生|艺考", "培训"),
    ("gongye", "工业制造", "机械|五金|管件|设备|工厂|制造|加工|金属|模具|电气", "机械"),
    ("fuzhuang", "服装", "服装|女装|男装|童装|鞋|服饰|面料|纺织", "服装"),
    ("shipin", "食品", "食品|零食|茶叶|农产品|生鲜|粮油|调味", "食品"),
]

BUYER_RE = re.compile(r"(买[^，。；]{0,6}的?人|想买|准备买|需要买|要买|买[^，。；]{1,8}的客户|业主|消费者)")
SELLER_RE = re.compile(r"(门店|店铺|厂家|工厂|厂子|\u5382|商家|老板|经营者|加盟|开店|做生意|做[^，。；]{1,6}生意)")

CITY_RE = re.compile(r"(富阳|杭州|余杭|萧山|临安|宁波|上海|苏州|义乌|同城)")


def _template(side, tpl):
    """没有现成包时，按行业套模板生成一组词。"""
    if side == "buyer":
        return [f"{tpl} 踩坑", f"{tpl} 被坑", f"{tpl} 求推荐",
                f"{tpl} 怎么选", f"{tpl} 多少钱"]
    return [f"{tpl}店 没生意", f"{tpl} 门店 引流", f"{tpl} 线上 获客",
            f"{tpl} 没客户", f"{tpl} 怎么做抖音"]


def parse(text, force_side=None, force_pack=None):
    t = str(text or "").strip()
    if not t:
        return {"ok": False, "err": "空输入"}

    # 1 行业
    pid, label, word = None, None, None
    for _id, _label, _re, _w in INDUSTRIES:
        if re.search(_re, t):
            pid, label, word = _id, _label, _w
            break

    # 2 买家 / 商家
    is_buyer = bool(BUYER_RE.search(t))
    is_seller = bool(SELLER_RE.search(t))
    if force_side in ("buyer", "seller"):
        side = force_side
        reason = "用户指定"
    elif is_seller and not is_buyer:
        side, reason = "seller", "句子里出现了门店/厂/商家/老板，判为商家端"
    elif is_buyer and not is_seller:
        side, reason = "buyer", "句子里出现『买…的人/想买/业主』，判为买家端"
    elif is_buyer and is_seller:
        side, reason = "seller", "买家与商家词同时出现，按商家端（我们能承接的是商家）"
    else:
        side, reason = "seller", "没识别到明确对象，默认商家端（买家是我们的客户的客户）"

    # 3 地域
    m = CITY_RE.search(t)
    city = m.group(1) if m else ""

    # 4 复用已有包 / 生成临时包
    if force_pack:
        pid = force_pack
    exist = None
    # 买家端口径不复用商家端包（词表完全不同），单独生成 <id>_buyer
    if pid and side != "buyer":
        p = os.path.join(PACKS, pid + ".json")
        if os.path.exists(p):
            try:
                exist = json.load(open(p, encoding="utf-8"))
            except Exception:
                exist = None

    note = ""
    if exist:
        pack_id = exist.get("id") or pid
        keywords = exist.get("keywords") or []
        note = "复用已有行业包 %s（%s）" % (pack_id, exist.get("name") or "")
    else:
        if not label:
            label, word = "通用", "生意|客户"
            pid = pid or "generic"
        pack_id = (pid + "_buyer") if side == "buyer" else pid
        keywords = _template(side, word)
        pack = {
            "id": pack_id, "name": f"{label}（{'买家端' if side == 'buyer' else '商家端'}）",
            "customer": f"{label}商家" if side == "seller" else f"想买{label}的人",
            "sell": "官网 / 小程序商城 / AI 客服 / 线上获客工作台",
            "keywords": keywords,
            "core": word,
            "need": "没客户|没生意|没订单|接不到单|获客|引流|客源|线上|抖音|小红书|团购|私域|怎么做|多少钱|报价|求推荐|被坑|踩坑|太贵",
            "noise": "厂家直销|招代理|招商加盟|批发|一件代发|免费设计|免费量尺",
            "intent_strong": ["没客户", "没生意", "没订单", "接不到单", "获客", "引流", "求推荐", "多少钱", "报价"],
            "intent_medium": ["门店", "工厂", "线上", "抖音", "小红书", "私域", "转化", "成交", "客流", "被坑", "踩坑"],
            "intent_exclude": ["厂家直销", "招代理", "招商加盟", "批发", "一件代发", "免费设计", "干货", "教程", "教你", "操盘", "代运营", "陪跑"],
            "generated": True, "from_text": t,
        }
        f = os.path.join(PACKS, pack_id + ".json")
        if not os.path.exists(f):
            os.makedirs(PACKS, exist_ok=True)
            json.dump(pack, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            note = "新建行业包 %s（%s）" % (pack_id, pack["name"])
        else:
            note = "行业包 %s 已存在，直接复用" % pack_id

    if side == "buyer":
        note += "｜注意：买家端口径实测产出极低（docs/18：5 词只出 6 条，全是业主与装修博主），不建议放量。"

    if city:
        note += "｜地域偏好：%s（当前采集器不做地域硬过滤，需人工按 ip_region 挑）" % city

    return {"ok": True, "pack_id": pack_id, "industry": label or "通用", "side": side,
            "side_reason": reason, "city": city, "keywords": keywords, "note": note, "text": t}


if __name__ == "__main__":
    import sys
    print(json.dumps(parse(" ".join(sys.argv[1:]) or "帮我找需要买家具的人"), ensure_ascii=False, indent=1))
