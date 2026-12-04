#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""官方 doubao-cli 本地常驻扫码台后端。

单个登录二维码受服务端短 TTL 约束，无法改成永久有效；本台长期挂着网页，
后端定时把过期码换成最新有效码，页面自动刷新，扫到成功为止。

环境变量覆盖（均可选）：
  DOUBAO_CLI_NODE   node 可执行路径；默认 PATH 探测，再回退常见 sandbox 路径
  DOUBAO_CLI_ENTRY  CLI 入口 run.cjs；默认由 DOUBAO_CLI_ISO 拼接
  DOUBAO_CLI_ISO    隔离安装目录（npm i 所在目录）
  DOUBAO_CLI_STAGE  状态/码图目录；默认脚本同级 stage
  DOUBAO_CLI_PORT   本地端口；默认 8951

仅托管本地静态文件 + 子进程管理；不逆向登录协议，不改军团后端。
"""
import json
import os
import re
import shutil
import subprocess
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


def _resolve_node():
    v = os.environ.get("DOUBAO_CLI_NODE")
    if v and os.path.exists(v):
        return v
    from shutil import which
    w = which("node")
    if w:
        return w
    fallback = (
        r"C:\Users\李宜晋\AppData\Local\Doubao\User Data\sandbox_runtime"
        r"\bases\fa694f517e5995233c80a9a8db5212c2\node\node.exe"
    )
    if os.path.exists(fallback):
        return fallback
    raise SystemExit("node not found: set DOUBAO_CLI_NODE")


NODE = _resolve_node()
ISO = os.environ.get("DOUBAO_CLI_ISO", "")
CLI = os.environ.get("DOUBAO_CLI_ENTRY") or os.path.join(
    ISO, r"node_modules\@bytedance\doubao-cli\scripts\run.cjs")
STAGE = os.environ.get("DOUBAO_CLI_STAGE") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "stage")
PORT = int(os.environ.get("DOUBAO_CLI_PORT", "8951"))
RUNTIME = 3600

STATUS = os.path.join(STAGE, "status.json")
QR = os.path.join(STAGE, "qr.png")
OUT = os.path.join(STAGE, "login_out.txt")
ERR = os.path.join(STAGE, "login_err.txt")

CREATE_NO_WINDOW = 0x08000000
DETACHED_PROCESS = 0x00000008

popen = None


def write_status(state, msg=""):
    d = {"state": state, "msg": msg, "ts": time.strftime("%H:%M:%S")}
    with open(STATUS, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def read_text(p):
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def verify():
    try:
        r = subprocess.run([NODE, CLI, "auth", "status", "--verify"],
                            capture_output=True, timeout=30)
        return r.returncode == 0
    except Exception:
        return False


def start_login():
    global popen
    for f in (OUT, ERR, QR):
        try:
            os.remove(f)
        except OSError:
            pass
    so = open(OUT, "w", encoding="utf-8")
    se = open(ERR, "w", encoding="utf-8")
    popen = subprocess.Popen(
        [NODE, CLI, "login", "--qr=png"],
        cwd=ISO or None, stdout=so, stderr=se,
        creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS)


def stop_login():
    global popen
    if popen is not None:
        pid = popen.pid
        try:
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                           creationflags=CREATE_NO_WINDOW, timeout=5)
        except Exception:
            pass
        try:
            popen.wait(timeout=5)
        except Exception:
            pass
        popen = None


def http_serve():
    os.chdir(STAGE)

    class H(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


def main():
    os.makedirs(STAGE, exist_ok=True)
    if not os.path.exists(CLI):
        raise SystemExit(f"CLI entry missing: {CLI}；先按 SKILL.md 隔离安装 @bytedance/doubao-cli")
    threading.Thread(target=http_serve, daemon=True).start()
    write_status("waiting", "启动中")
    start_login()
    t0 = time.time()

    while time.time() - t0 < RUNTIME:
        if verify():
            write_status("ok", "已登录")
            print("LOGIN OK", flush=True)
            time.sleep(60)
            return

        out = read_text(OUT)
        m = re.search(r"QR_IMAGE=(\S+)", out)
        if m and os.path.exists(m.group(1)):
            try:
                shutil.copy(m.group(1), QR)
            except OSError:
                pass

        if popen is not None and popen.poll() is not None:
            err = read_text(ERR)
            if "expired" in err or "过期" in err or "unavailable" in err:
                write_status("expired", "码已过期，自动换新")
            else:
                write_status("expired", "登录进程退出，自动重启")
            stop_login()
            time.sleep(2)
            start_login()
        else:
            write_status("waiting", "等待扫码")

        time.sleep(3)

    write_status("timeout", "台运行超时，需重开")


if __name__ == "__main__":
    main()
