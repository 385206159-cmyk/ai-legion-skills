#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""话题卡 -> 配音 + timeline.ts + 出片清单（v3：人物库轮换 + 任意句数）

用法（Windows）:
  python build_episode.py --topic price
  python build_episode.py --topic ai-replace --topics topics_v3.json
  python build_episode.py --list
"""
import argparse, json, math, os, subprocess, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = r"F:\cc\products\ai-legion-skills\skills\promo-film\template"
FFPROBE = r"C:\Tools\ffmpeg\bin\ffprobe.exe"
FPS = 30
LEAD = 0.15

CARD_LEN = {"phone": 96, "form": 105, "days": 78}

# 镜头类型 -> H3 提示词。两种机位：低头看手机 / 抬头说话。
# 2026-12-07 按 legion4 的头动铁律（commit 3a908f9，6% 脸宽门禁）改：明确写「头别动」，
# 原来写的 "small natural head movement" 会放任 H3 点头/摇头，实测我们自己的片子已到 5.88% 脸宽，逼近红线。
VISUAL = {
    "down": "looking down at a black phone in hand, brow slightly furrowed, speaking low to themselves, head held still, no nodding",
    "up": "looking up at the person across the desk, speaking one short flat sentence, head held still, no nodding, no shaking, no head tilt",
    "cam": "looking straight into the camera, calm steady tone, head held still, no nodding, minimal head movement",
}

CAST = {}


def load_cast():
    p = os.path.join(SKILL, "cast.json")
    data = json.load(open(p, encoding="utf-8"))["cast"]
    by = {}
    for c in data:
        by[c["id"]] = c
        by[c["name"]] = c
    return by


def resolve(who):
    c = CAST.get(who)
    if not c:
        raise SystemExit(f"人物库里没有 {who}（检查 cast.json）")
    return c


def probe_dur(path):
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return float(out.stdout.strip())


def tts(text, path, c):
    import asyncio
    import edge_tts
    os.makedirs(os.path.dirname(path), exist_ok=True)

    async def run():
        com = edge_tts.Communicate(text, c["voice"], rate=c["rate"], pitch=c["pitch"])
        await com.save(path)

    asyncio.run(run())


def grid_len(sec):
    need = math.ceil((sec + 0.5) * 24)
    return 17 * max(1, math.ceil((need - 5) / 17.0)) + 5


def js(v):
    return json.dumps(v, ensure_ascii=False)


def build_topic(topic, tts_on=True):
    slug = topic["slug"]
    lines = topic["lines"]
    if len(lines) < 6:
        raise SystemExit(f"{slug}: 台词至少 6 句，实际 {len(lines)}")
    vo_dir = os.path.join(TEMPLATE, "public", "drama", "vo", slug)

    persons = [resolve(ln["who"]) for ln in lines]

    durs = []
    for i, ln in enumerate(lines, 1):
        p = os.path.join(vo_dir, f"n{i}.mp3")
        if tts_on or not os.path.exists(p):
            tts(ln["line"], p, persons[i - 1])
            print(f"  tts n{i} {persons[i-1]['name']} {ln['line'][:18]}...")
        d = probe_dur(p)
        durs.append(d)
        print(f"  n{i} {d:.3f}s")

    shots, clips = [], []
    cur = 0

    def host(i, ln):
        nonlocal cur
        f = max(40, round((durs[i - 1] + LEAD) * FPS))
        p = persons[i - 1]
        shot = ln.get("shot") or ("down" if i == 1 else "up")
        s = {"id": f"s{len(shots)+1}", "from": cur, "to": cur + f, "kind": "host",
             "clip": f"{slug}/n{i}", "audio": f"vo/{slug}/n{i}",
             "who": p["label"], "line": ln["line"]}
        clips.append({"n": i, "who": p["id"], "line": ln["line"],
                      "image": p["img"][shot], "audio": f"n{i}.mp3",
                      "sec": round(durs[i - 1], 3), "length": grid_len(durs[i - 1]),
                      "trim": round(durs[i - 1] + LEAD, 3), "seed": 200 + i,
                      "prefix": f"drama3/{slug}/n{i}",
                      "visual": VISUAL.get(shot, VISUAL["up"]), "shot": shot})
        if ln.get("cta"):
            s["cta"] = True
            if ln.get("ctaText"):
                s["ctaText"] = ln["ctaText"]
            if ln.get("ctaSub"):
                s["ctaSub"] = ln["ctaSub"]
        shots.append(s)
        cur += f

    def card(kind, data=None, variant=None):
        nonlocal cur
        f = CARD_LEN[kind]
        s = {"id": f"s{len(shots)+1}", "from": cur, "to": cur + f, "kind": kind}
        if variant:
            s["variant"] = variant
        if data:
            s["data"] = data
        shots.append(s)
        cur += f

    n = len(lines)
    # 第 1 句之后上「搜出来的同行」；倒数第 2 句之后铺三张卡；最后一句收在动作上
    host(1, lines[0])
    card("phone", topic["phoneMiss"], "miss")
    for i in range(2, n):
        host(i, lines[i - 1])
    card("form", topic["form"])
    card("days", topic["days"])
    card("phone", topic["phoneHit"], "hit")
    host(n, lines[n - 1])

    total = cur
    body = ",\n".join("  " + js(s) for s in shots)
    ts = f"""export type ShotKind = 'host' | 'phone' | 'form' | 'days';

export type CardRow = {{ name: string; sub: string; hit?: boolean }};

export type CardData = {{
  query?: string;
  sources?: string;
  headline?: string;
  rows?: CardRow[];
  verdict?: string;
  title?: string;
  titleSub?: string;
  formItems?: {{ label: string; note: string }}[];
  formFooter?: string;
  formNo?: string;
  big?: string;
  bigPrefix?: string;
  bigSuffix?: string;
  list?: string[];
  tail?: string;
}};

export type Shot = {{
  id: string;
  from: number;
  to: number;
  kind: ShotKind;
  clip?: string;
  audio?: string;
  who?: string;
  line?: string;
  note?: string;
  cta?: boolean;
  ctaText?: string;
  ctaSub?: string;
  zoom?: number;
  flip?: boolean;
  variant?: 'miss' | 'hit';
  data?: CardData;
}};

// 由 build_episode.py 生成 · 话题 {slug} · {topic['title']}
// 每镜长度 = 台词音频 + {LEAD}s；素材已裁到同长，切在话音落下处。
export const SHOTS: Shot[] = [
{body},
];

export const TOTAL = SHOTS[SHOTS.length - 1].to;
export const CUTS = SHOTS.slice(1).map((s) => s.from);
export const PAGES = SHOTS.length;
"""
    with open(os.path.join(TEMPLATE, "src", "drama", "timeline.ts"), "w", encoding="utf-8") as fh:
        fh.write(ts)

    manifest = {"slug": slug, "title": topic["title"], "industry": topic.get("industry"),
                "cast": sorted(set(c["id"] for c in persons)),
                "totalFrames": total, "seconds": round(total / FPS, 2), "clips": clips}
    wd = os.path.join(SKILL, "_work", slug)
    os.makedirs(wd, exist_ok=True)
    open(os.path.join(wd, "timeline.ts"), "w", encoding="utf-8").write(ts)
    json.dump(manifest, open(os.path.join(wd, "manifest.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    print(f"\n[OK] {slug}: {total} 帧 / {total/FPS:.1f}s  人物 {', '.join(manifest['cast'])}")
    print(f"     清单 -> {wd}\\manifest.json")
    if total / FPS > 42:
        print("     [WARN] 超过 42s，需要删句子")
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic")
    ap.add_argument("--topics", default="topics.json")
    ap.add_argument("--no-tts", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    global CAST
    CAST = load_cast()
    path = a.topics if os.path.isabs(a.topics) else os.path.join(SKILL, a.topics)
    topics = json.load(open(path, encoding="utf-8"))["topics"]
    if a.list:
        for t in topics:
            print(f"{t['slug']:<12} {t.get('status',''):<10} {t.get('industry',''):<6} {t['title']}")
        return
    if not a.topic:
        sys.exit("需要 --topic <slug>，或 --list")
    t = next((x for x in topics if x["slug"] == a.topic), None)
    if not t:
        sys.exit(f"没有话题 {a.topic}")
    build_topic(t, tts_on=not a.no_tts)


if __name__ == "__main__":
    main()
