# -*- utf-8 -*-
"""daily_pack_run.py —— 每日赛道轮换采集 + 判级统计 + 台账 + 简报。

用法：
  python daily_pack_run.py            # 按星期自动选赛道
  python daily_pack_run.py gongye     # 指定赛道
停止条件：单跑最长等 20 分钟；超时记失败，不无限等；8912 不通直接退出（不自己起浏览器）。
"""
import datetime
import json
import os
import sqlite3
import sys
import time
import urllib.request

API = "http://127.0.0.1:8912"
OUT = r"F:\cc\products\_dsh_home\out"
LEDGER_DB = r"F:\cc\products\chat_hub.db"

# 周一…周日轮换（0=周一）
ROTATION = ["canyin", "jiaju", "meiye", "canyin", "jiaju", "meiye", "canyin"]  # gongye 已 blacklist（规则第10条），验证出 A>=2 再回


def req(path, body=None, timeout=15):
    if body is None:
        r = urllib.request.urlopen(API + path, timeout=timeout)
    else:
        r = urllib.request.urlopen(urllib.request.Request(
            API + path, data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST"), timeout=timeout)
    return json.loads(r.read().decode("utf-8"))


def main():
    today = datetime.date.today()
    pack = (sys.argv[1].strip() if len(sys.argv) > 1 and sys.argv[1].strip() else ROTATION[today.weekday()])
    stamp = today.strftime("%Y%m%d")

    # 0) 包必须先过 JSON 体检：坏包会让采集器静默回退到模板词（2026-12-09 踩过）
    PQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "industry_packs", pack + ".json")
    if not os.path.exists(PQ):
        print("STOP=PACK_MISSING %s" % PQ)
        return 2
    try:
        pk = json.load(open(PQ, encoding="utf-8"))
        if not pk.get("keywords"):
            raise ValueError("keywords 为空")
    except Exception as e:
        print("STOP=PACK_BROKEN %s %s" % (pack, str(e)[:120]))
        return 2

    # 1) 探活
    try:
        req("/api/huoke/health")
    except Exception as e:
        print("STOP=API_DOWN %s" % str(e)[:120])
        return 3

    # 2) 起采集
    t0 = time.time()
    try:
        run = req("/api/huoke/nl_run", {"pack": pack, "max_videos": 2, "dry": False})
    except Exception as e:
        print("STOP=RUN_FAIL %s" % str(e)[:120])
        return 4
    if not run.get("ok"):
        print("STOP=RUN_FAIL %s" % run.get("err"))
        return 4
    tid = int(run.get("task_id") or 0)
    print("START pack=%s task=%s" % (pack, tid))

    # 3) 等终态（最长 20 分钟）
    status = ""
    while time.time() - t0 < 1200:
        time.sleep(15)
        try:
            rows = (req("/api/huoke/tasks?limit=3").get("rows") or [])
        except Exception:
            continue
        cur = next((r for r in rows if int(r.get("id") or 0) == tid), None)
        if cur and cur.get("status") not in ("运行中",):
            status = cur.get("status") or ""
            break
    if not status:
        print("STOP=TIMEOUT_20MIN task=%s（采集可能仍在跑，稍后手动查）" % tid)
        status = "超时"

    # 4) 统计
    stat = {"A": 0, "B": 0, "C": 0}
    rows_all = []
    for tier in ("A", "B", "C"):
        try:
            d = req("/api/huoke/leads?tier=%s&limit=200&biz=%s" % (tier, pack))
            rows_all += (d.get("rows") or [])
            stat[tier] = int(d.get("total") or 0)
        except Exception:
            pass

    # 5) 台账
    note = ("赛道轮换采集 pack=%s status=%s｜A=%d B=%d C=%d｜累计本赛道线索 %d 条" %
            (pack, status, stat["A"], stat["B"], stat["C"], len(rows_all)))
    try:
        c = sqlite3.connect(LEDGER_DB)
        cur = c.cursor()
        cur.execute("SELECT MAX(id) FROM ledger")
        mx = cur.fetchone()[0] or 0
        row = (mx + 1, datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "获客",
               "赛道轮换采集 %s" % pack, note)
        try:
            cur.execute("INSERT INTO ledger(id,ts,kind,title,content) VALUES(?,?,?,?,?)", row)
        except sqlite3.IntegrityError:
            row = (mx + 2,) + row[1:]
            cur.execute("INSERT INTO ledger(id,ts,kind,title,content) VALUES(?,?,?,?,?)", row)
        c.commit()
        c.close()
        led = "ledger=#%d" % row[0]
    except Exception as e:
        led = "ledger=FAIL(%s)" % str(e)[:60]

    # 6) 简报
    rp = os.path.join(OUT, "pack_report_%s_%s.md" % (stamp, pack))
    lines = ["# 赛道简报 %s · %s" % (pack, stamp), "",
             "- 状态：%s（task %s）" % (status, tid),
             "- 结果：A=%d / B=%d / C=%d" % (stat["A"], stat["B"], stat["C"]),
             "- 台账：%s" % led, "", "## A 级（需人工抽检 3 条主页）"]
    for x in [r for r in rows_all if r.get("tier") == "A"][:12]:
        lines.append("- #%s %s [%s] %s" % (x.get("id"), x.get("nickname"), x.get("ip_region"),
                                           (x.get("text") or "")[:60]))
    lines += ["", "## B 级（看主页再定）"]
    for x in [r for r in rows_all if r.get("tier") == "B"][:12]:
        lines.append("- #%s %s [%s] %s" % (x.get("id"), x.get("nickname"), x.get("ip_region"),
                                           (x.get("text") or "")[:60]))
    open(rp, "w", encoding="utf-8").write("\n".join(lines))

    print("DONE pack=%s status=%s A=%d B=%d C=%d report=%s %s" %
          (pack, status, stat["A"], stat["B"], stat["C"], rp, led))
    return 0


if __name__ == "__main__":
    sys.exit(main())
