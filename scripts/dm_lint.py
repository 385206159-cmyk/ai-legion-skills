# -*- utf-8 -*-
"""
dm_lint.py —— 私信发送前的红线闸（之前缺的就是这道）

为什么要有它：
  2026-12-09 一天发了 8 条私信，8 条全部带「3000 起」，4.5 小时零回复。
  而运营规则写得很清楚：私信里一律不报总价、不报数字，问价只反问行业与内销/出口。
  规则在文档里，执行走的是话术库里的旧模板——两套系统没连上，等于没有规则。
  这个脚本把规则变成可执行断言：命中即 FAIL，不许发。

用法：
  python dm_lint.py --text "一段话术"          # 单条校验
  python dm_lint.py --today                    # 校验 out/dm_today_*.json 里全部条目
  python dm_lint.py --db                       # 扫库里所有已存话术，出违规清单
  python dm_lint.py --db --json out.json       # 违规清单落盘
退出码：有违规 = 1，全过 = 0（可直接当流程闸门用）
"""
import argparse
import glob
import json
import os
import re
import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8")

DB = r"C:\Users\李宜晋\AppData\Local\AI交付军团\data\legion.db"
OUT = r"F:\cc\products\_dsh_home\out"

# 红线：每条都对应一条已写死的业务规则，不是我的偏好
RULES = [
    ("R1_报总价", r"\d+(\.\d+)?\s*(起|元|万|块|w|W)", "私信不报总价，只反问行业与内销/出口"),
    ("R2_报数字", r"(?<!\d)\d{3,}(?!\d)", "私信不出现三位以上数字（价格/工期数字都不报）"),
    ("R3_联系方式", r"(微信|威信|vx|VX|Vx|加我|手机号|电话|二维码|扫码)", "不发联系方式，聊到能落地再给"),
    ("R4_过度承诺", r"(保证|稳赚|包上首页|承诺.{0,8}(排名|询盘|第一))", "不承诺排名与询盘数"),
    ("R5_禁词", r"(赋能|闭环|一站式|打造|助力|深耕|专业团队|行业领先|解决方案提供商|生态)", "禁用空话词"),
]


def lint(text: str):
    text = text or ""
    bad = []
    for name, pat, reason in RULES:
        m = re.search(pat, text)
        if m:
            bad.append({"rule": name, "hit": m.group(0), "reason": reason})
    return bad


def show(tag, text, bad):
    if bad:
        print("[FAIL] %s  %s" % (tag, ",".join("%s(%s)" % (b["rule"], b["hit"]) for b in bad)))
        print("        >> %s" % text.replace("\n", " / ")[:90])
    else:
        print("[PASS] %s  %s" % (tag, text.replace("\n", " / ")[:90]))


def do_today():
    files = sorted(glob.glob(os.path.join(OUT, "dm_today_*.json")))
    if not files:
        print("没找到 dm_today_*.json")
        return 2
    d = json.load(open(files[-1], encoding="utf-8"))
    rows = d.get("rows") if isinstance(d, dict) else d
    rows = rows or []
    nfail = 0
    for r in rows:
        bad = lint(r.get("msg") or r.get("text") or "")
        show("lead %s %s" % (r.get("lead_id"), r.get("nickname")), r.get("msg") or "", bad)
        if bad:
            nfail += 1
    print("\n合计 %d 条，FAIL %d 条，PASS %d 条" % (len(rows), nfail, len(rows) - nfail))
    return 1 if nfail else 0


def do_db(json_path=None):
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("SELECT id,nickname,dm FROM c_leads WHERE dm IS NOT NULL AND dm<>''")
    rows = cur.fetchall()
    con.close()
    hits = []
    for lid, nick, dm in rows:
        bad = lint(dm)
        if bad:
            hits.append({"lead_id": lid, "nickname": nick, "dm": dm,
                         "rules": [b["rule"] for b in bad]})
    print("库内话术 %d 条，违规 %d 条，合规 %d 条" % (len(rows), len(hits), len(rows) - len(hits)))
    by_rule = {}
    for h in hits:
        for r in h["rules"]:
            by_rule[r] = by_rule.get(r, 0) + 1
    for k, v in sorted(by_rule.items(), key=lambda x: -x[1]):
        print("  %-14s %d 条" % (k, v))
    if json_path:
        json.dump(hits, open(json_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("清单已落盘:", json_path)
    return 1 if hits else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text")
    ap.add_argument("--today", action="store_true")
    ap.add_argument("--db", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.text is not None:
        bad = lint(a.text)
        show("text", a.text, bad)
        sys.exit(1 if bad else 0)
    elif a.today:
        sys.exit(do_today())
    elif a.db:
        sys.exit(do_db(a.json))
    else:
        ap.print_help()
