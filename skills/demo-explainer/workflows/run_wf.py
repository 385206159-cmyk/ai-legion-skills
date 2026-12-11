# -*- coding: utf-8 -*-
"""
跑一个工作流模板：填参数 -> 上传素材 -> 提交 ComfyUI -> 轮询 -> 收产物。

用法
----
    & $py run_wf.py t01_sdxl_t2i --set prompt="机房特写" --set seed=123
    & $py run_wf.py t02_sdxl_i2i --set image=D:\\pics\\a.png --set denoise=0.5
    & $py run_wf.py t03_img_upscale --set image=hw-01.png
    & $py run_wf.py t05_h3_lipsync_shot --set image=face.png --set audio=s1.wav --set length=90
    & $py run_wf.py t10_vhs_extract --set video=shot.mp4 --set frames=24
    & $py run_wf.py t01_sdxl_t2i --dry          # 只打印最终 prompt，不提交

约定
----
* --set 的键名必须在该模板 params 里；类型按 params 默认值推断（int/float/str）。
* image / audio / video 这类素材参数：给本地绝对路径会自动拷进 ComfyUI input 目录；
  给纯文件名则视为已在 input 目录里。
* --out 指定收集目录，产物会从 ComfyUI output 拷过来并打印本地路径。
"""
import argparse
import io
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
import uuid

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
COMFY_INPUT = r"F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\input"
COMFY_OUTPUT = r"F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\output"
MEDIA_KEYS = ("image", "audio", "video", "start_image", "end_image")


def load_index():
    p = os.path.join(HERE, "index.json")
    if not os.path.exists(p):
        raise SystemExit("缺 index.json，先跑 build_templates.py --export")
    with io.open(p, encoding="utf-8") as f:
        return {t["id"]: t for t in json.load(f)["templates"]}


def cast(old, new):
    if isinstance(old, bool):
        return str(new).lower() in ("1", "true", "yes")
    if isinstance(old, int) and not isinstance(old, bool):
        return int(float(new))
    if isinstance(old, float):
        return float(new)
    return str(new)


def stage_media(key, val):
    """把本地素材送进 ComfyUI input 目录，返回 ComfyUI 侧文件名。"""
    if not os.path.isabs(val):
        if not os.path.exists(os.path.join(COMFY_INPUT, val)):
            raise SystemExit("素材 %s 在 input 目录里找不到：%s" % (key, val))
        return val
    if not os.path.exists(val):
        raise SystemExit("素材不存在：%s" % val)
    name = "%s_%s" % (key, os.path.basename(val))
    dst = os.path.join(COMFY_INPUT, name)
    shutil.copy2(val, dst)
    print("  素材入 input: %s" % name)
    return name


def build(tpl, sets):
    path = os.path.join(HERE, tpl["file"])
    with io.open(path, encoding="utf-8") as f:
        wf = json.load(f)

    params = dict(tpl["params"])
    # 先用模板默认值铺底；媒体参数默认值是 "@image" 这类占位，留空强制 --set
    vals = {}
    for k, dv in params.items():
        if isinstance(dv, str) and dv.startswith("@"):
            continue
        vals["@" + k] = dv
    for k, v in sets.items():
        if k not in params:
            raise SystemExit("模板 %s 没有参数 %s，可选：%s" % (tpl["id"], k, list(params)))
        if k in MEDIA_KEYS:
            vals["@" + k] = stage_media(k, v)
        else:
            vals["@" + k] = cast(params[k], v)

    def sub(v):
        if isinstance(v, str) and v.startswith("@"):
            if v not in vals:
                raise SystemExit("参数 %s 未赋值（该模板默认值是占位符，必须 --set）" % v)
            return vals[v]
        return v

    for nid, node in wf.items():
        for k, v in list(node["inputs"].items()):
            node["inputs"][k] = sub(v)
    return wf


def submit(wf, port):
    body = json.dumps({"prompt": wf, "client_id": str(uuid.uuid4())},
                      ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request("http://127.0.0.1:%d/prompt" % port, data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)["prompt_id"]
    except urllib.error.HTTPError as e:
        txt = e.read().decode("utf-8", "ignore")
        raise SystemExit("提交被拒 HTTP %s\n%s" % (e.code, txt[:2000]))


def wait(pid, port, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/history/%s" % (port, pid),
                                        timeout=10) as r:
                h = json.load(r)
        except Exception:
            h = {}
        if h.get(pid):
            return h[pid].get("outputs") or {}, time.time() - t0
        print("  等待 %ds" % int(time.time() - t0), flush=True)
        time.sleep(15)
    raise SystemExit("超时，pid=%s 可用 /history 续查" % pid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("template")
    ap.add_argument("--set", action="append", default=[], metavar="k=v")
    ap.add_argument("--out", default="")
    ap.add_argument("--port", type=int, default=8190)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--fit", action="store_true",
                    help="按 image 参数的原图比例自动算 width/height（长边取 --set width 的值）")
    ap.add_argument("--timeout", type=int, default=3600)
    a = ap.parse_args()

    idx = load_index()
    if a.template not in idx:
        raise SystemExit("没有模板 %s，可选：%s" % (a.template, sorted(idx)))
    tpl = idx[a.template]

    sets = {}
    for s in a.set:
        if "=" not in s:
            raise SystemExit("--set 要写成 k=v：%s" % s)
        k, v = s.split("=", 1)
        k = k.strip()
        # 中文值一律走文件：PowerShell 5.1 把中文 argv 按 ANSI 代码页传，会变问号/乱码，
        # 结果等于给模型一个空 prompt。写成 --set prompt=@p.txt 读 UTF-8 文件最稳。
        if v.startswith("@"):
            fp = v[1:]
            if not os.path.exists(fp):
                raise SystemExit("--set %s=@%s 指向的文件不存在" % (k, fp))
            with io.open(fp, encoding="utf-8-sig") as f:
                v = f.read().strip()
        sets[k] = v

    wf = build(tpl, sets)
    print("模板 %s（%s，%d 节点）" % (tpl["id"], tpl["tier"], tpl["nodes"]))

    if a.fit and "image" in sets and "width" in tpl["params"]:
        from PIL import Image
        src = sets["image"]
        path = src if os.path.isabs(src) else os.path.join(COMFY_INPUT, src)
        iw, ih = Image.open(path).size
        base = float(sets.get("width") or tpl["params"].get("width") or 1024)
        scale = base / float(max(iw, ih))
        nw = max(64, int(round(iw * scale / 16.0)) * 16)
        nh = max(64, int(round(ih * scale / 16.0)) * 16)
        hit = 0
        for nid, node in wf.items():
            if isinstance(node["inputs"].get("width"), int):
                node["inputs"]["width"] = nw
                hit = 1
            if isinstance(node["inputs"].get("height"), int):
                node["inputs"]["height"] = nh
        print("  按原图 %dx%d → 出图 %dx%d%s" % (iw, ih, nw, nh, "" if hit else "（该模板无尺寸参数，未改）"))

    if a.dry:
        print(json.dumps(wf, ensure_ascii=False, indent=1)[:4000])
        return 0

    pid = submit(wf, a.port)
    print("已提交 pid=%s" % pid)
    # 回显真正进模型的 prompt，防中文被控制台吃掉（历史上踩过：等于给空 prompt）
    for nid, node in wf.items():
        if node["class_type"] in ("CLIPTextEncode", "TextEncodeQwenImageEditPlus", "MiniMaxH3ImageToVideo"):
            t = node["inputs"].get("text") or node["inputs"].get("prompt")
            if isinstance(t, str) and t:
                print("  %s[%s] prompt: %s" % (nid, node["class_type"], t[:60].replace("\n", " ")))
    outs, cost = wait(pid, a.port, a.timeout)
    print("完成，耗时 %.1fs" % cost)

    got = []
    for nid, o in outs.items():
        for bucket in ("images", "gifs", "video", "videos"):
            for f in (o.get(bucket) or []):
                sub = f.get("subfolder", "")
                full = os.path.join(COMFY_OUTPUT, sub, f["filename"])
                got.append(full)
                print("  产物:", full)
    if not got:
        print("注意：outputs 里没有文件，看 ComfyUI 控制台报错")

    if a.out and got:
        os.makedirs(a.out, exist_ok=True)
        for p in got:
            if os.path.exists(p):
                d = os.path.join(a.out, os.path.basename(p))
                shutil.copy2(p, d)
                print("  已收集:", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
