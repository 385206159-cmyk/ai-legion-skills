# -*- coding: utf-8 -*-
"""Build a HyperFrames 9:16 composition from a video.json script.

Usage:
    python build_project.py video.json --out path/to/project

The generated project is self-contained: index.html, vendor/gsap.min.js,
assets/, hyperframes.json, package.json, meta.json.
"""
from __future__ import annotations

import argparse
import html
import json
import shutil
import sys
from pathlib import Path
from typing import Any


def esc(value: Any) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def fmt(value: float) -> str:
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return text or "0"


def lines(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value]
    return [line for line in str(value).split("\n") if line.strip()]


def text_html(value: Any) -> str:
    return "<br>".join(esc(line) for line in lines(value))


def asset_copy(src: str, project: Path) -> str:
    """Copy a local asset into assets/ and return the relative path."""
    if not src:
        return ""
    raw = str(src).strip().strip('"')
    if raw.startswith(("http://", "https://")):
        print(f"[warn] remote asset kept as URL: {raw}", file=sys.stderr)
        return raw
    source = Path(raw)
    if not source.is_absolute():
        source = (Path.cwd() / source).resolve()
    if not source.exists():
        print(f"[warn] asset missing: {source}", file=sys.stderr)
        return ""
    assets = project / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    target = assets / source.name
    if source.resolve() != target.resolve():
        shutil.copy2(source, target)
    return f"assets/{target.name}"


def scene_shell(scene: dict[str, Any], index: int, total: int, body: str) -> str:
    start = num(scene.get("start"))
    duration = num(scene.get("duration"), 4.0)
    caption = scene.get("caption", "")
    kind = str(scene.get("type", "bullets"))
    caption_html = f'<div class="caption anim">{esc(caption)}</div>' if caption else ""
    subtitle = scene.get("subtitle", "")
    subtitle_html = f'<div class="subtitle anim">{esc(subtitle)}</div>' if subtitle else ""
    return f'''  <div class="scene clip" id="scene-{index}" data-kind="{esc(kind)}" data-start="{fmt(start)}" data-duration="{fmt(duration)}" data-track-index="0">
    <div class="scene-bg"></div>
    <div class="scene-body">{body}</div>
    {caption_html}
    {subtitle_html}
    <div class="scene-index">{index:02d} / {total:02d}</div>
  </div>'''


def head(scene: dict[str, Any], accent: str = "") -> str:
    kicker = scene.get("kicker", "")
    title = scene.get("title", "")
    sub = scene.get("sub", "")
    kicker_html = f'<div class="kicker anim">{esc(kicker)}</div>' if kicker else ""
    sub_html = f'<div class="sub anim">{esc(sub)}</div>' if sub else ""
    return f'''<div class="scene-head">
      {kicker_html}
      <h2 class="scene-title anim {accent}">{text_html(title)}</h2>
      {sub_html}
    </div>'''


def scene_hook(scene: dict[str, Any]) -> str:
    kicker = scene.get("kicker", "")
    title = scene.get("title", "")
    sub = scene.get("sub", "")
    stat = scene.get("stat", "")
    stat_label = scene.get("stat_label", "")
    stat_html = f'''<div class="hook-stat anim">
      <div class="hook-stat-value">{esc(stat)}</div>
      <div class="hook-stat-label">{esc(stat_label)}</div>
    </div>''' if stat else ""
    kicker_html = f'<div class="kicker anim">{esc(kicker)}</div>' if kicker else ""
    sub_html = f'<div class="sub anim">{esc(sub)}</div>' if sub else ""
    return f'''<div class="hook">
      {kicker_html}
      <h1 class="hook-title anim">{text_html(title)}</h1>
      {sub_html}
      {stat_html}
    </div>'''


def scene_browser(scene: dict[str, Any]) -> str:
    url = scene.get("url", "your-site.com")
    rows = scene.get("lines", [])
    body = []
    for item in rows:
        if isinstance(item, dict):
            label = item.get("label", "")
            hot = bool(item.get("hot", False))
            note = item.get("note", "")
        else:
            label, hot, note = str(item), False, ""
        cls = "browser-line anim hot" if hot else "browser-line anim"
        note_html = f'<span class="browser-note">{esc(note)}</span>' if note else ""
        body.append(f'<div class="{cls}"><span>{esc(label)}</span>{note_html}</div>')
    return f'''{head(scene)}
    <div class="browser anim">
      <div class="browser-bar">
        <span class="dot"></span><span class="dot"></span><span class="dot"></span>
        <div class="url">{esc(url)}</div>
      </div>
      <div class="browser-body">
        {''.join(body)}
        <div class="scan"></div>
      </div>
    </div>
    <div class="browser-foot anim">{esc(scene.get("foot", "演示站 · 首屏诊断"))}</div>'''


def scene_metric(scene: dict[str, Any]) -> str:
    value = scene.get("value", "0")
    unit = scene.get("unit", "")
    label = scene.get("label", "")
    note = scene.get("note", "")
    return f'''{head(scene)}
    <div class="metric anim">
      <div class="metric-value">{esc(value)}<span class="metric-unit">{esc(unit)}</span></div>
      <div class="metric-label">{esc(label)}</div>
      <div class="metric-note">{esc(note)}</div>
    </div>'''


def scene_bullets(scene: dict[str, Any]) -> str:
    items = scene.get("items", [])
    rows = []
    for i, item in enumerate(items, 1):
        if isinstance(item, dict):
            title = item.get("title", "")
            note = item.get("note", "")
        else:
            title, note = str(item), ""
        note_html = f'<div class="bullet-note">{esc(note)}</div>' if note else ""
        rows.append(f'''<div class="bullet anim">
          <div class="bullet-num">{i:02d}</div>
          <div class="bullet-main"><div class="bullet-title">{esc(title)}</div>{note_html}</div>
        </div>''')
    return f'''{head(scene)}
    <div class="bullets">{''.join(rows)}</div>'''


def scene_spec(scene: dict[str, Any]) -> str:
    rows = scene.get("rows", [])
    body = []
    for row in rows:
        if isinstance(row, (list, tuple)) and len(row) >= 2:
            key, val = row[0], row[1]
        elif isinstance(row, dict):
            key, val = row.get("key", ""), row.get("value", "")
        else:
            key, val = str(row), ""
        body.append(f'<div class="spec-row anim"><div class="spec-key">{esc(key)}</div><div class="spec-val">{esc(val)}</div></div>')
    hd = scene.get("head") or ["客户要查的", "首屏要给的"]
    hd_html = f'<div class="spec-head"><span>{esc(hd[0])}</span><span>{esc(hd[1] if len(hd) > 1 else "")}</span></div>'
    return f'''{head(scene)}
    <div class="spec anim">
      {hd_html}
      {''.join(body)}
    </div>'''


def scene_chat(scene: dict[str, Any]) -> str:
    messages = scene.get("messages", [])
    body = []
    for msg in messages:
        if isinstance(msg, dict):
            side = "right" if msg.get("side") == "right" else "left"
            text = msg.get("text", "")
            who = msg.get("who", "")
        else:
            side, text, who = "left", str(msg), ""
        who_html = f'<div class="chat-who">{esc(who)}</div>' if who else ""
        body.append(f'''<div class="chat-row {side} anim">
          {who_html}<div class="chat-bubble">{esc(text)}</div>
        </div>''')
    return f'''{head(scene)}
    <div class="chat anim">
      <div class="chat-top"><span class="chat-dot"></span>{esc(scene.get("who", "客户 · 微信"))}</div>
      <div class="chat-body">{''.join(body)}</div>
      <div class="chat-tag">{esc(scene.get("tag", "脱敏演示"))}</div>
    </div>'''


def scene_split(scene: dict[str, Any]) -> str:
    left = scene.get("left", {}) or {}
    right = scene.get("right", {}) or {}
    def panel(data: dict[str, Any], tone: str) -> str:
        rows = "".join(f'<div class="split-line">{esc(x)}</div>' for x in data.get("lines", []))
        return f'''<div class="split-panel {tone} anim">
          <div class="split-kicker">{esc(data.get("kicker", ""))}</div>
          <div class="split-value">{esc(data.get("value", ""))}</div>
          <div class="split-title">{esc(data.get("title", ""))}</div>
          {rows}
        </div>'''
    return f'''{head(scene)}
    <div class="split">{panel(left, "old")}{panel(right, "new")}</div>'''


def scene_image(scene: dict[str, Any], project: Path) -> str:
    src = asset_copy(str(scene.get("image", "")), project)
    if src:
        media = f'<img class="scene-image" src="{esc(src)}" alt="">'
    else:
        media = '<div class="scene-image missing"></div>'
    return f'''{head(scene, "over-image")}
    <div class="image-stage anim" data-layout-allow-overflow>
      {media}
      <div class="image-scrim"></div>
      <div class="image-caption">{esc(scene.get("image_caption", ""))}</div>
    </div>'''


def scene_quote(scene: dict[str, Any]) -> str:
    return f'''<div class="quote-wrap">
      <div class="quote-mark anim">“</div>
      <div class="quote-text anim">{text_html(scene.get("quote", scene.get("title", "")))}</div>
      <div class="quote-by anim">{esc(scene.get("by", ""))}</div>
    </div>'''


def scene_chapter(scene: dict[str, Any]) -> str:
    """章节卡 / 目录卡：黑底 + 白粗体大标题 + 一行彩色注 + 可选编号目录。

    对标"本地部署工作流获取渠道"那类教程片的标题页：
    一屏只讲一件事，标题用最大字，卖点/提醒用一句话压在最下面，颜色只上在注上。
    """
    kicker = scene.get("kicker", "")
    title = scene.get("title", "")
    sub = scene.get("sub", "")
    note = scene.get("note", "")
    tone = str(scene.get("tone", "green"))
    items = scene.get("items", []) or []
    kicker_html = f'<div class="chapter-kicker anim">{esc(kicker)}</div>' if kicker else ""
    sub_html = f'<div class="chapter-sub anim">{esc(sub)}</div>' if sub else ""
    note_html = f'<div class="chapter-note anim tone-{esc(tone)}">{esc(note)}</div>' if note else ""
    rows = []
    for i, item in enumerate(items, 1):
        if isinstance(item, str):
            item = {"title": item}
        no = str(item.get("no", i))
        name = item.get("title", item.get("name", ""))
        tip = item.get("note", item.get("tip", ""))
        item_tone = str(item.get("tone", tone))
        tip_html = f'<div class="ci-note tone-{esc(item_tone)}">{esc(tip)}</div>' if tip else ""
        rows.append(
            f'''      <div class="chapter-item anim">
        <div class="ci-no">{esc(no)}</div>
        <div class="ci-main"><div class="ci-name">{esc(name)}</div>{tip_html}</div>
      </div>'''
        )
    items_html = f'<div class="chapter-items">\n{chr(10).join(rows)}\n    </div>' if rows else ""
    return f'''<div class="chapter">
      {kicker_html}
      <h1 class="chapter-title anim">{text_html(title)}</h1>
      <div class="chapter-rule anim"></div>
      {sub_html}
      {items_html}
      {note_html}
    </div>'''


def scene_end(scene: dict[str, Any], brand: dict[str, Any]) -> str:
    name = scene.get("brand", brand.get("name", "佑心宁容"))
    # 合规：片尾默认不落域名。抖音自律公约/DOU+ 明确「视频含链接、站外导流」属禁止项，
    # 需要露出网址必须显式传 site（并自行承担审核风险）。默认值空串，不拼 anything。
    site = scene.get("site", brand.get("site", ""))
    title = scene.get("title", "")
    cta = scene.get("cta", "")
    site_html = f'<span class="end-site">{esc(site)}</span>' if site else ""
    # kicker 同理不给默认值：默认串会把上一条片的口径（如"本地部署"）带到任意题材。
    kick = scene.get("kicker", "")
    kick_html = f'<div class="end-kicker anim">{esc(kick)}</div>' if kick else ""
    return f'''<div class="end">
      {kick_html}
      <h1 class="end-title anim">{text_html(title)}</h1>
      <div class="end-cta anim">{esc(cta)}</div>
      <div class="end-brand anim"><span class="end-dot"></span>{esc(name)}{site_html}</div>
    </div>'''


def build_scene(scene: dict[str, Any], index: int, total: int, project: Path, brand: dict[str, Any]) -> str:
    kind = str(scene.get("type", "bullets"))
    if kind == "hook":
        body = scene_hook(scene)
    elif kind == "browser":
        body = scene_browser(scene)
    elif kind == "metric":
        body = scene_metric(scene)
    elif kind == "bullets":
        body = scene_bullets(scene)
    elif kind == "spec":
        body = scene_spec(scene)
    elif kind == "chat":
        body = scene_chat(scene)
    elif kind == "split":
        body = scene_split(scene)
    elif kind == "image":
        body = scene_image(scene, project)
    elif kind == "quote":
        body = scene_quote(scene)
    elif kind == "chapter":
        body = scene_chapter(scene)
    elif kind == "end":
        body = scene_end(scene, brand)
    else:
        raise ValueError(f"unknown scene type: {kind}")
    return scene_shell(scene, index, total, body)


CSS = r'''
@font-face {
  font-family: "NotoSansSC";
  src: url("vendor/fonts/NotoSansCJKsc-Regular.otf") format("opentype");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "NotoSansSC";
  src: url("vendor/fonts/NotoSansCJKsc-Bold.otf") format("opentype");
  font-weight: 700 900;
  font-style: normal;
  font-display: swap;
}
:root {
  --ground: #07080a;
  --panel: #101216;
  --panel-2: #15181d;
  --ink: #f6f1e7;
  --muted: #a49d90;
  --gold: #e8b45a;
  --red: #ff4a3d;
  --green: #45d09a;
  --line: rgba(246, 241, 231, .14);
  --font: "NotoSansSC", sans-serif;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); font-family: var(--font); }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); color: var(--ink); }
.bg {
  position: absolute; inset: 0;
  background:
    radial-gradient(720px 600px at 14% 8%, rgba(232, 180, 90, .16), transparent 62%),
    radial-gradient(820px 720px at 92% 92%, rgba(255, 74, 61, .10), transparent 66%),
    linear-gradient(160deg, #0b0d10 0%, #07080a 52%, #090a0c 100%);
}
.bg::after {
  content: ""; position: absolute; inset: 0; opacity: .18;
  background-image: repeating-linear-gradient(0deg, rgba(255,255,255,.035) 0 1px, transparent 1px 4px);
  pointer-events: none;
}
.brand { display: none; }
.brand-dot { width: 10px; height: 10px; border-radius: 50%; background: var(--gold); box-shadow: 0 0 18px rgba(232,180,90,.55); }
.progress { position: absolute; z-index: 21; left: 0; right: 0; bottom: 0; height: 5px; background: var(--gold); transform-origin: left center; }
.scene { position: absolute; inset: 0; overflow: hidden; background: transparent; }
.scene-bg { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(255,255,255,.015), transparent 38%); }
.scene-body { position: absolute; left: 120px; right: 120px; top: 260px; bottom: 260px; }
.scene-index { position: absolute; right: 120px; bottom: 260px; font-size: 28px; letter-spacing: .12em; color: #9a9184; }
.kicker { font-size: 28px; letter-spacing: .16em; text-transform: uppercase; color: var(--gold); margin-bottom: 22px; }
.scene-head { position: relative; z-index: 5; }
.scene-title { font-size: 66px; line-height: 1.18; font-weight: 800; letter-spacing: -.035em; color: var(--ink); }
.scene-title.over-image { text-shadow: 0 2px 20px rgba(0,0,0,.65); }
.sub { margin-top: 20px; font-size: 30px; line-height: 1.5; color: var(--muted); }
.caption { position: absolute; z-index: 30; left: 120px; right: 120px; bottom: 300px; padding: 14px 18px 14px 24px; border-left: 3px solid var(--gold); background: linear-gradient(90deg, rgba(7,8,10,.82), rgba(7,8,10,.25)); font-size: 32px; line-height: 1.45; color: var(--ink); }
.subtitle { position: absolute; z-index: 31; left: 0; right: 0; bottom: 150px; margin: 0 auto; width: fit-content; max-width: 880px; padding: 12px 26px; border-radius: 12px; background: rgba(0,0,0,.66); font-size: 40px; line-height: 1.34; font-weight: 700; letter-spacing: .01em; color: #fff; text-align: center; }
.scene[data-kind="chapter"] .subtitle { display: none; }

.hook { position: relative; height: 100%; display: flex; flex-direction: column; justify-content: flex-start; padding-top: 30px; }
.hook-title { font-size: 92px; line-height: 1.14; font-weight: 900; letter-spacing: -.045em; color: var(--ink); }
.hook-title { text-wrap: balance; }
.hook .sub { margin-top: 28px; font-size: 34px; color: var(--muted); }
.hook-stat { margin-top: 54px; display: flex; align-items: flex-end; gap: 18px; }
.hook-stat-value { font-size: 150px; line-height: .9; font-weight: 900; color: var(--red); letter-spacing: -.06em; }
.hook-stat-label { padding-bottom: 12px; font-size: 28px; line-height: 1.3; color: var(--muted); }

.browser { position: absolute; left: 0; right: 0; top: 250px; border: 1px solid var(--line); border-radius: 28px; overflow: hidden; background: #12151a; box-shadow: 0 26px 80px rgba(0,0,0,.45); }
.browser-bar { height: 78px; display: flex; align-items: center; gap: 12px; padding: 0 26px; background: #1a1d23; border-bottom: 1px solid var(--line); }
.dot { width: 13px; height: 13px; border-radius: 50%; background: #3a3f47; }
.url { flex: 1; height: 42px; margin-left: 8px; border-radius: 11px; background: #0c0e12; color: #8b93a0; font-size: 28px; display: flex; align-items: center; padding: 0 18px; overflow: hidden; white-space: nowrap; }
.browser-body { position: relative; min-height: 720px; padding: 34px 38px 42px; }
.browser-line { display: flex; align-items: center; justify-content: space-between; min-height: 94px; padding: 0 26px; margin-bottom: 16px; border: 1px solid transparent; border-radius: 14px; background: rgba(255,255,255,.025); font-size: 34px; color: #d8d2c6; }
.browser-line.hot { border-color: var(--red); background: rgba(255,74,61,.09); color: #fff; box-shadow: inset 0 0 0 1px rgba(255,74,61,.15); }
.browser-note { font-size: 28px; color: var(--red); letter-spacing: .02em; }
.scan { position: absolute; left: 32px; right: 32px; top: 34px; height: 6px; background: linear-gradient(90deg, transparent, rgba(232,180,90,.75), transparent); opacity: .6; }
.browser-foot { position: absolute; left: 0; right: 0; bottom: 110px; text-align: center; font-size: 28px; letter-spacing: .08em; color: #a49d90; }

.metric { position: absolute; left: 0; right: 0; top: 310px; text-align: center; }
.metric-value { font-size: 330px; line-height: .86; font-weight: 900; letter-spacing: -.09em; color: var(--red); }
.metric-unit { font-size: 62px; margin-left: 10px; letter-spacing: 0; color: var(--ink); }
.metric-label { margin-top: 30px; font-size: 48px; font-weight: 700; color: var(--ink); }
.metric-note { margin-top: 18px; font-size: 28px; color: var(--muted); }

.bullets { position: absolute; left: 0; right: 0; top: 300px; }
.bullet { display: flex; gap: 26px; padding: 26px 0; border-bottom: 1px solid var(--line); }
.bullet-num { width: 56px; flex: 0 0 56px; font-size: 28px; font-weight: 800; color: var(--gold); padding-top: 4px; }
.bullet-title { font-size: 40px; line-height: 1.25; font-weight: 700; }
.bullet-note { margin-top: 8px; font-size: 28px; line-height: 1.4; color: var(--muted); }

.spec { position: absolute; left: 0; right: 0; top: 290px; border: 1px solid var(--line); border-radius: 22px; overflow: hidden; background: rgba(16,18,22,.82); }
.spec-head, .spec-row { display: grid; grid-template-columns: 1fr 1.2fr; }
.spec-head { padding: 20px 28px; background: rgba(232,180,90,.10); color: var(--gold); font-size: 28px; letter-spacing: .1em; }
.spec-row { padding: 27px 28px; border-top: 1px solid var(--line); }
.spec-key { font-size: 28px; color: var(--muted); }
.spec-val { font-size: 34px; font-weight: 800; color: var(--ink); }

.chat { position: absolute; left: 0; right: 0; top: 300px; height: 780px; border: 1px solid var(--line); border-radius: 30px; overflow: hidden; background: #0f1115; }
.chat-top { height: 84px; display: flex; align-items: center; gap: 12px; padding: 0 28px; background: #171a20; border-bottom: 1px solid var(--line); font-size: 28px; color: var(--muted); }
.chat-dot { width: 12px; height: 12px; border-radius: 50%; background: var(--green); }
.chat-body { padding: 34px 28px; display: flex; flex-direction: column; gap: 18px; }
.chat-row { display: flex; flex-direction: column; align-items: flex-start; }
.chat-row.right { align-items: flex-end; }
.chat-who { margin: 0 0 7px 8px; font-size: 28px; color: rgba(246,241,231,.38); }
.chat-bubble { max-width: 760px; padding: 18px 22px; border-radius: 18px; background: #22262d; font-size: 28px; line-height: 1.45; color: var(--ink); }
.chat-row.right .chat-bubble { background: rgba(232,180,90,.16); border: 1px solid rgba(232,180,90,.24); }
.chat-tag { position: absolute; left: 28px; bottom: 22px; font-size: 28px; letter-spacing: .1em; color: rgba(246,241,231,.62); }

.split { position: absolute; left: 0; right: 0; top: 300px; display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
.split-panel { min-height: 760px; border: 1px solid var(--line); border-radius: 24px; padding: 30px 26px; background: rgba(16,18,22,.9); }
.split-panel.old { border-color: rgba(255,74,61,.28); }
.split-panel.new { border-color: rgba(69,208,154,.3); }
.split-kicker { font-size: 28px; letter-spacing: .1em; color: var(--muted); }
.split-value { margin-top: 16px; font-size: 104px; line-height: .95; font-weight: 900; letter-spacing: -.06em; color: var(--red); }
.split-panel.new .split-value { color: var(--green); }
.split-title { margin-top: 18px; font-size: 28px; line-height: 1.35; color: var(--ink); }
.split-line { margin-top: 14px; font-size: 28px; line-height: 1.35; color: var(--muted); }

.image-stage { position: absolute; left: 0; right: 0; top: 210px; height: 1160px; border-radius: 24px; overflow: hidden; border: 1px solid var(--line); }
.scene-image { width: 100%; height: 100%; object-fit: cover; }
.scene-image.missing { background: #15181d; }
.image-scrim { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(7,8,10,.15) 0%, rgba(7,8,10,.72) 72%, rgba(7,8,10,.96) 100%); }
.image-caption { position: absolute; left: 34px; right: 34px; bottom: 44px; font-size: 30px; line-height: 1.45; color: var(--ink); }

.quote-wrap { position: relative; height: 100%; display: flex; flex-direction: column; justify-content: center; }
.quote-mark { font-size: 150px; line-height: .8; color: var(--gold); }
.quote-text { margin-top: 18px; font-size: 62px; line-height: 1.35; font-weight: 700; letter-spacing: -.02em; }
.quote-by { margin-top: 30px; font-size: 28px; color: var(--muted); }

.end { position: relative; height: 100%; display: flex; flex-direction: column; justify-content: center; }
.end-kicker { font-size: 28px; letter-spacing: .16em; color: var(--gold); }
.end-title { margin-top: 24px; font-size: 76px; line-height: 1.16; font-weight: 900; letter-spacing: -.04em; }
.end-cta { margin-top: 38px; font-size: 34px; line-height: 1.5; color: var(--ink); }
.end-cta { padding: 20px 24px; border: 1px solid rgba(232,180,90,.4); border-radius: 16px; background: rgba(232,180,90,.08); }
.end-brand { margin-top: 56px; display: flex; align-items: center; gap: 12px; font-size: 30px; font-weight: 700; }
.end-dot { width: 12px; height: 12px; border-radius: 50%; background: var(--gold); }
.end-site { margin-left: 8px; font-size: 28px; font-weight: 400; color: var(--muted); }

/* chapter：黑底标题卡 / 目录卡（对标教程片章节页，一屏只讲一件事） */
.scene[data-kind="chapter"] { background: #000; }
.scene[data-kind="chapter"] .scene-bg { display: none; }
.scene[data-kind="chapter"] .scene-index { color: #7a7a7a; }
/* 章节卡不叠字幕：口播走音轨，卡面只留标题/目录，避免条目被字幕压住 */
.scene[data-kind="chapter"] .caption { display: none; }
.chapter { position: relative; height: 100%; display: flex; flex-direction: column; justify-content: center; }
.chapter-kicker { margin-bottom: 26px; font-size: 28px; letter-spacing: .22em; color: #8a8a8a; }
.chapter-title { font-size: 104px; line-height: 1.08; font-weight: 900; letter-spacing: -.045em; color: #fff; text-wrap: balance; }
.chapter-rule { width: 120px; height: 12px; margin-top: 34px; background: var(--red); }
.chapter-sub { margin-top: 26px; font-size: 34px; line-height: 1.45; color: #b5b5b5; }
.chapter-items { margin-top: 52px; display: flex; flex-direction: column; }
.chapter-item { display: flex; gap: 28px; padding: 22px 0; border-bottom: 1px solid rgba(255,255,255,.12); }
.chapter-item:last-child { border-bottom: none; }
.ci-no { flex: 0 0 62px; padding-top: 6px; font-size: 34px; font-weight: 900; color: var(--gold); }
.ci-name { font-size: 46px; line-height: 1.22; font-weight: 800; color: #fff; }
.ci-note { margin-top: 8px; font-size: 28px; line-height: 1.35; }
.chapter-note { margin-top: 56px; font-size: 32px; line-height: 1.42; }
.tone-green { color: var(--green); }
.tone-gold { color: var(--gold); }
.tone-red { color: var(--red); }
'''

JS = r'''
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const TOTAL = __TOTAL__;

document.querySelectorAll('.scene').forEach((scene) => {
  const start = parseFloat(scene.dataset.start || '0');
  const duration = parseFloat(scene.dataset.duration || '4');
  const items = scene.querySelectorAll('.anim');
  if (items.length) {
    // 首场必须在第 0 帧就可见：短视频封面取第一帧，不能从空白渐入。
    if (start <= 0.02) {
      tl.set(items, { y: 0, opacity: 1, filter: 'none' }, 0);
    } else {
      tl.fromTo(items,
        { y: 26, opacity: 0, filter: 'blur(7px)' },
        { y: 0, opacity: 1, filter: 'blur(0px)', duration: 0.52, stagger: 0.055, ease: 'power3.out' },
        start + 0.04
      );
    }
    tl.to(items, { opacity: 0, y: -10, duration: 0.18, ease: 'power2.in' }, start + duration - 0.22);
  }
  const image = scene.querySelector('.scene-image');
  if (image) {
    tl.fromTo(image, { scale: 1.09 }, { scale: 1.0, duration: Math.max(duration, 0.1), ease: 'none' }, start);
  }
  const scan = scene.querySelector('.scan');
  if (scan) {
    tl.fromTo(scan, { y: 0, opacity: 0 }, { y: 650, opacity: 0.55, duration: 1.9, ease: 'power1.inOut' }, start + 0.2);
    tl.to(scan, { opacity: 0, duration: 0.2 }, start + 2.2);
  }
});

tl.fromTo('.progress', { scaleX: 0 }, { scaleX: 1, duration: TOTAL, ease: 'none' }, 0);
window.__timelines['main'] = tl;
tl.seek(0);
'''


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a HyperFrames portrait composition from JSON")
    parser.add_argument("script", help="video.json path")
    parser.add_argument("--out", required=True, help="output project directory")
    args = parser.parse_args()

    script_path = Path(args.script).resolve()
    data = json.loads(script_path.read_text(encoding="utf-8-sig"))
    project = Path(args.out).resolve()
    project.mkdir(parents=True, exist_ok=True)

    brand = data.get("brand", {}) or {}
    scenes = data.get("scenes", []) or []
    if not scenes:
        raise SystemExit("video.json has no scenes")

    total = max(num(s.get("start")) + num(s.get("duration"), 4.0) for s in scenes)
    declared = num(data.get("duration"), total)
    if abs(declared - total) > 0.01:
        print(f"[warn] declared duration {declared}s != scene end {total}s; using scene end", file=sys.stderr)
        declared = total

    scene_html = "\n".join(
        build_scene(scene, i, len(scenes), project, brand) for i, scene in enumerate(scenes, 1)
    )

    audio_src = asset_copy(str(data.get("audio", "")), project)
    audio_html = f'  <audio id="main-audio" class="clip" data-start="0" data-duration="{fmt(declared)}" data-track-index="1" data-has-audio="true" src="{esc(audio_src)}"></audio>' if audio_src else ""

    page = f'''<!doctype html>
<html lang="zh-CN" data-resolution="portrait">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1920" />
  <title>{esc(data.get("name", "HyperFrames video"))}</title>
  <style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{fmt(declared)}" data-width="1080" data-height="1920" data-fps="30">
  <div class="bg"></div>

  <div class="progress"></div>
{scene_html}
{audio_html}
</div>
<script src="vendor/gsap.min.js"></script>
<script>{JS.replace("__TOTAL__", fmt(declared))}</script>
</body>
</html>
'''
    (project / "index.html").write_text(page, encoding="utf-8")

    vendor = project / "vendor"
    vendor.mkdir(parents=True, exist_ok=True)
    shutil.copy2(Path(__file__).resolve().parent.parent / "vendor" / "gsap.min.js", vendor / "gsap.min.js")
    fonts_src = Path(__file__).resolve().parent.parent / "vendor" / "fonts"
    fonts_dst = vendor / "fonts"
    fonts_dst.mkdir(parents=True, exist_ok=True)
    for font in fonts_src.glob("*.otf"):
        shutil.copy2(font, fonts_dst / font.name)

    (project / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True},
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    (project / "package.json").write_text(json.dumps({
        "name": data.get("slug", "hyperframes-video"),
        "private": True,
        "type": "module",
        "scripts": {
            "check": "npx --yes hyperframes@0.10.10 check",
            "render": "npx --yes hyperframes@0.10.10 render",
        },
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    (project / "meta.json").write_text(json.dumps({
        "id": data.get("slug", "hyperframes-video"),
        "name": data.get("name", "HyperFrames video"),
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "duration": declared,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"OK -> {project}")
    print(f"scenes={len(scenes)} duration={fmt(declared)}s assets={len(list((project / 'assets').glob('*'))) if (project / 'assets').exists() else 0}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())








