# -*- utf-8 -*-
"""desk_server.py —— 获客工作台的独立小服务（端口 8912）。

为什么不直接挂在 8911：8911 跑的是打包好的 AI交付军团.exe（frozen），改 legion.py 源码不会生效，
重打包成本高于本功能的价值。所以工作台单独起一个轻进程，直接复用 huoke_core 与 nl_task，
读同一个 legion.db；8911 那条老链路完全不动。

页面：http://127.0.0.1:8912/desk
接口：GET /api/huoke/tasks|leads|dashboard|health    POST /api/huoke/nl_parse|nl_run
"""
import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import huoke_core  # noqa: E402
import nl_task  # noqa: E402

PORT = 8912
WORKER = r"F:\cc\products\_dsh_home\worker"
NODE = r"F:\cc\products\_dsh_home\tools\node-v22.23.2-win-x64\node.exe"
OUT = r"F:\cc\products\_dsh_home\out"
PACKS = os.path.join(HERE, "industry_packs")


def _leads_by_biz(biz, tier, lim):
    """按行业包过滤线索（工作台只该看本赛道的，不把建站老库混进来）。"""
    import sqlite3
    c = sqlite3.connect(huoke_core.DB)
    c.row_factory = sqlite3.Row
    try:
        sql = "SELECT * FROM c_leads WHERE biz_line=?"
        args = [biz]
        if tier:
            sql += " AND tier=?"
            args.append(tier)
        sql += " ORDER BY id DESC LIMIT ?"
        args.append(lim)
        rows = [dict(r) for r in c.execute(sql, args).fetchall()]
        tq = "SELECT COUNT(*) FROM c_leads WHERE biz_line=?"
        ta = [biz]
        if tier:
            tq += " AND tier=?"
            ta.append(tier)
        tot = c.execute(tq, ta).fetchone()[0]
        return {"ok": True, "rows": rows, "total": tot, "biz": biz, "tier": tier}
    finally:
        c.close()


class H(BaseHTTPRequestHandler):
    def _j(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _html(self, text, code=200):
        body = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

    # ---------------- GET ----------------
    def do_GET(self):
        u = urlparse(self.path)
        p, q = u.path, parse_qs(u.query)
        if p in ("/desk", "/", "/desk/"):
            f = os.path.join(HERE, "huoke_desk.html")
            if not os.path.exists(f):
                return self._html("缺 huoke_desk.html", 404)
            return self._html(open(f, encoding="utf-8").read())
        huoke_core.init()
        if p == "/api/huoke/tasks":
            return self._j(huoke_core.list_tasks(int((q.get("limit") or ["20"])[0])))
        if p == "/api/huoke/leads":
            biz = (q.get("biz") or [""])[0].strip()
            tier = (q.get("tier") or [None])[0] or None
            lim = int((q.get("limit") or ["20"])[0])
            if biz:
                return self._j(_leads_by_biz(biz, tier, lim))
            return self._j(huoke_core.list_leads(tier=tier, limit=lim))
        if p == "/api/huoke/dashboard":
            return self._j(huoke_core.dashboard())
        if p == "/api/huoke/health":
            return self._j({"ok": True, "port": PORT, "packs": sorted(
                f[:-5] for f in os.listdir(PACKS) if f.endswith(".json"))})
        return self._j({"ok": False, "err": "no route " + p}, 404)

    # ---------------- POST ----------------
    def do_POST(self):
        u = urlparse(self.path)
        p = u.path
        try:
            ln = int(self.headers.get("Content-Length") or 0)
            d = json.loads(self.rfile.read(ln).decode("utf-8") or "{}") if ln else {}
        except Exception:
            d = {}
        if p == "/api/huoke/nl_parse":
            return self._j(nl_task.parse((d.get("text") or "").strip(),
                                         force_side=d.get("side"), force_pack=d.get("pack")))
        if p == "/api/huoke/nl_run":
            pack = (d.get("pack") or "").strip()
            if not pack or not os.path.exists(os.path.join(PACKS, pack + ".json")):
                return self._j({"ok": False, "err": "没有这个行业包：%s" % pack})
            mx = max(1, min(5, int(d.get("max_videos") or 2)))
            dry = bool(d.get("dry"))
            huoke_core.init()
            t = huoke_core.new_task("harvest", "工作台·%s" % pack,
                                    {"pack": pack, "max_videos": mx, "dry": dry}, total=0)
            logf = os.path.join(OUT, "pack_%s.log" % pack)
            args = [NODE, os.path.join(WORKER, "collect_pack.js"), pack, str(mx)] + (["dry"] if dry else [])
            fh = open(logf, "w", encoding="utf-8")
            env = dict(os.environ, DESK_TASK=str(t.get("task_id") or 0), CDP_PORT="9223")
            try:
                subprocess.Popen(args, cwd=WORKER, stdout=fh, stderr=subprocess.STDOUT,
                                 creationflags=0x08000000, env=env)
            except Exception as e:
                return self._j({"ok": False, "err": "启动失败：" + str(e)})
            return self._j({"ok": True, "task_id": t.get("task_id"), "log": logf})
        if p == "/api/huoke/ingest":
            pack = (d.get("pack") or "").strip()
            src = os.path.join(OUT, "pack_%s.json" % pack)
            if not os.path.exists(src):
                return self._j({"ok": False, "err": "还没有采集结果 pack_%s.json" % pack})
            py = r"F:\AI漫剧生产线\工具\py311\python.exe"
            cmd = [py, os.path.join(HERE, "pack_ingest.py"), pack] + (["--dry"] if d.get("dry") else [])
            r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, encoding="utf-8")
            out_txt = (r.stdout or r.stderr or "")
            tid = int(d.get("task_id") or 0)
            if tid > 0 and not d.get("dry"):
                last = [ln for ln in out_txt.splitlines() if ln.startswith("TOTAL")]
                huoke_core.init()
                huoke_core.task_finish(tid, "完成", (last[-1] if last else out_txt[-200:]))
            return self._j({"ok": True, "out": out_txt[-3000:]})
        return self._j({"ok": False, "err": "no route " + p}, 404)


if __name__ == "__main__":
    print("desk server on http://127.0.0.1:%d/desk" % PORT)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
