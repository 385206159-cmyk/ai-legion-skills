"""按行业自动发现抖音对标账号（免登录）。

路线：360 搜索索引里抓 douyin.com/user/ 主页链接 → 逐个打开主页核验昵称/粉丝/抖音号/简介
→ 行业词命中 + 粉丝门槛过滤 → 输出候选清单（Markdown + JSON）。

用法：
  python dy_discover.py --industry 装企 --limit 10 --out <目录>
  python dy_discover.py --query "装修公司 抖音号" --limit 5
"""
import argparse, json, pathlib, re, sys, time, urllib.parse, urllib.request
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
INDUSTRIES = HERE.parent / "industries.json"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
SUFFIX = ["抖音号", "抖音", "达人"]


def log(msg):
    print(msg, flush=True)


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9",
                "Referer": "https://www.so.com/"})
            with urllib.request.urlopen(req, timeout=25) as r:
                raw = r.read()
            for enc in ("utf-8", "gb18030"):
                try:
                    return raw.decode(enc)
                except Exception:
                    continue
        except Exception as e:
            if i == tries - 1:
                log(f"[warn] 抓取失败 {url}: {e}")
            time.sleep(1 + i)
    return ""


BLOCK = re.compile(r'<a[^>]*?data-mdurl="(https://www\.douyin\.com/user/[A-Za-z0-9_-]{40,})"[^>]*>(.*?)</a>', re.S)


def strip_tags(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).replace("&amp;", "&").strip()


def parse_so(html):
    out = []
    for m in BLOCK.finditer(html):
        url, title = m.group(1).split("?")[0], strip_tags(m.group(2))
        out.append({"url": url, "title": title})
    return out


def build_queries(aliases, extra=None):
    qs = []
    for a in aliases[:4]:
        for suf in SUFFIX:
            qs.append(f"{a} {suf}")
    if extra:
        qs += extra
    return qs


def parse_count(s):
    if not s:
        return None
    s = s.strip()
    mult = 1
    if s.endswith("万"):
        mult, s = 10000, s[:-1]
    elif s.endswith("亿"):
        mult, s = 100000000, s[:-1]
    try:
        return int(float(s) * mult)
    except Exception:
        return None


def scan_profile(pg, url):
    """一次打开主页：拦 aweme/post 取作品标题，同时读 DOM 公开资料。"""
    titles = []
    api_user = {}

    def on_resp(r):
        if "/aweme/v1/web/aweme/post/" in r.url:
            try:
                d = r.json()
            except Exception:
                return
            for it in (d.get("aweme_list") or []):
                t = (it.get("desc") or "").strip()
                if t:
                    titles.append(t)
        elif "/aweme/v1/web/user/profile/other/" in r.url:
            try:
                api_user.update(r.json().get("user") or {})
            except Exception:
                pass

    pg.on("response", on_resp)
    prof = {}
    try:
        pg.goto(url, wait_until="domcontentloaded", timeout=45000)
        time.sleep(4.5)
        pg.mouse.wheel(0, 700)
        time.sleep(1.5)
        prof = pg.evaluate("""() => {
            const t = (document.body.innerText || '').replace(/\\s+/g, ' ');
            const g = (k) => { const m = t.match(new RegExp(k + '\\\\s*([0-9.]+(?:万|亿)?)')); return m ? m[1] : null; };
            const uid = t.match(/抖音号[:：]\\s*([A-Za-z0-9_.-]+)/);
            const ip = t.match(/IP属地[:：]\\s*([\\u4e00-\\u9fa5]+)/);
            const bio = (document.querySelector('[data-e2e="user-bio"]') || {}).innerText || '';
            return {follower: g('粉丝'), liked: g('获赞'), works: g('作品'),
                    unique_id: uid ? uid[1] : null, ip: ip ? ip[1] : null,
                    bio: bio.replace(/\\s+/g, ' ').slice(0, 140),
                    nickname: ((document.querySelector('[data-e2e="user-info"]') || {}).innerText || '').split('\\n')[0]};
        }""")
    except Exception as e:
        log(f"[warn] 读主页失败 {url}: {e}")
    finally:
        pg.remove_listener("response", on_resp)
    prof["work_titles"] = titles[:20]
    if api_user:
        prof["nickname"] = prof.get("nickname") or api_user.get("nickname")
        prof["bio"] = prof.get("bio") or (api_user.get("signature") or "").replace("\n", " ")[:140]
        prof["follower"] = prof.get("follower") or (str(api_user["follower_count"]) if api_user.get("follower_count") else None)
    return prof


def search_users(pg, keyword, scrolls=8, wait=4.0, tries=3):
    """登录态下用抖音站内搜索（type=user&source=normal_search）按关键词找号。

    坑：直接访问 ?type=user 会随机弹滑块（#captcha_container）并返回 user_list=[]；
    带 source=normal_search 且重试刷新后正常。返回用户字典列表。
    """
    for attempt in range(1, tries + 1):
        users = {}

        def walk(o):
            if isinstance(o, dict):
                if o.get("sec_uid") and o.get("nickname"):
                    users.setdefault(o["sec_uid"], o)
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)

        def on_resp(r):
            u = r.url
            if "discover/search" in u or "general/search" in u:
                try:
                    walk(r.json())
                except Exception:
                    pass

        pg.on("response", on_resp)
        try:
            url = ("https://www.douyin.com/search/" + urllib.parse.quote(keyword)
                   + "?type=user&source=normal_search")
            if attempt > 1:
                pg.reload(wait_until="domcontentloaded", timeout=60000)
            else:
                pg.goto(url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(wait + (attempt - 1) * 2)
            if pg.query_selector("#captcha_container"):
                log(f"[风控] 「{keyword}」出现滑块，第 {attempt} 次回首页冷却后重试")
                try:
                    pg.goto("https://www.douyin.com/", wait_until="domcontentloaded", timeout=45000)
                    time.sleep(12 + attempt * 6)
                except Exception:
                    pass
                continue
            for _ in range(scrolls):
                pg.mouse.wheel(0, 1400)
                time.sleep(1.6)
                if pg.query_selector("#captcha_container"):
                    break
        except Exception as e:
            log(f"[warn] 站内搜索失败 {keyword}: {e}")
        finally:
            pg.remove_listener("response", on_resp)
        if users:
            log(f"[搜索] 「{keyword}」拿到 {len(users)} 个用户（第 {attempt} 次）")
            return list(users.values())
        log(f"[搜索] 「{keyword}」第 {attempt} 次为空，重试")
        time.sleep(3)
    return []



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--industry", default="")
    ap.add_argument("--query", action="append", default=[], help="自定义查询，可多次")
    ap.add_argument("--city", default="", help="地域词，如 富阳/杭州；登录态站内搜索用")
    ap.add_argument("--via", choices=["web", "douyin"], default="web",
                    help="web=360 搜索索引（免登录）；douyin=站内搜索（需先 dy_login.py）")
    ap.add_argument("--login-profile", default=str(pathlib.Path.home() / ".cache/douyin-audit/profile_login"))
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--max-candidates", type=int, default=36)
    ap.add_argument("--min-fans", type=int, default=500)
    ap.add_argument("--max-fans", type=int, default=300000, help="超过视为大号/媒体号，不作本地对标")
    ap.add_argument("--min-score", type=int, default=45)
    ap.add_argument("--pages", type=int, default=2, help="360 每查询翻页数")
    ap.add_argument("--out", default="")
    ap.add_argument("--profile-dir", default=str(pathlib.Path.home() / ".cache/douyin-audit/profile_discover"))
    a = ap.parse_args()

    aliases = []
    if a.industry:
        data = json.loads(INDUSTRIES.read_text(encoding="utf-8"))
        ind = data["industries"].get(a.industry)
        if not ind:
            raise SystemExit(f"未知行业 {a.industry}，可选：{list(data['industries'])}")
        aliases = ind.get("aliases", [])
    queries = build_queries(aliases) if (aliases and a.via == "web") else list(aliases[:6])
    if a.city:
        queries += [f"{aliases[0] if aliases else ''} {a.city}".strip(),
                    f"{aliases[0] if aliases else ''} {a.city} 抖音号".strip()]
    queries += a.query
    if not queries:
        raise SystemExit("需要 --industry 或 --query")

    raw = {}
    presets = {}
    if a.via == "douyin":
        prof_dir = pathlib.Path(a.login_profile)
        if not (prof_dir / "login_ok.txt").exists():
            raise SystemExit(f"没有登录态：先跑 python dy_login.py 扫码（{prof_dir}）")
        with sync_playwright() as p:
            b = p.chromium.launch_persistent_context(str(prof_dir), executable_path=CHROME,
                                                    headless=False, user_agent=UA,
                                                    args=["--disable-blink-features=AutomationControlled"])
            pg = b.pages[0] if b.pages else b.new_page()
            seen_q = []
            for q in queries:
                if q in seen_q:
                    continue
                seen_q.append(q)
                for u in search_users(pg, q):
                    sec = u.get("sec_uid")
                    if not sec:
                        continue
                    raw.setdefault("https://www.douyin.com/user/" + sec,
                                   {"url": "https://www.douyin.com/user/" + sec,
                                    "title": u.get("nickname") or "", "query": q})
                    presets[sec] = u
                time.sleep(2)
            b.close()
        log(f"[search] 站内搜索 {len(seen_q)} 条，命中账号 {len(raw)} 个")
    else:
        for q in queries:
            for pn in range(1, a.pages + 1):
                url = "https://www.so.com/s?q=" + urllib.parse.quote(q) + f"&pn={pn}"
                for r in parse_so(fetch(url)):
                    raw.setdefault(r["url"], {"url": r["url"], "title": r["title"], "query": q})
                time.sleep(0.6)
        log(f"[search] 查询 {len(queries)} 条，命中主页链接 {len(raw)} 个")

    # 先用标题里的行业词粗筛
    def title_hit(t):
        return [x for x in aliases if x in t] if aliases else []

    cands = sorted(raw.values(), key=lambda r: -len(title_hit(r["title"])))
    cands = cands[: a.max_candidates]

    results = []
    with sync_playwright() as p:
        b = p.chromium.launch_persistent_context(a.profile_dir, executable_path=CHROME, headless=True,
                                                user_agent=UA)
        pg = b.pages[0] if b.pages else b.new_page()
        for i, c in enumerate(cands, 1):
            sec = c["url"].rsplit("/", 1)[-1]
            pre = presets.get(sec) or {}
            prof = scan_profile(pg, c["url"])
            if pre:
                prof["nickname"] = prof.get("nickname") or pre.get("nickname")
                prof["bio"] = prof.get("bio") or (pre.get("signature") or "").replace("\n", " ")[:140]
                if not prof.get("follower") and pre.get("follower_count"):
                    prof["follower"] = str(pre["follower_count"])
                if not prof.get("unique_id"):
                    prof["unique_id"] = pre.get("unique_id") or pre.get("short_id")
            name = (prof.get("nickname") or "").strip()
            if not name:
                log(f"[{i}] 跳过（读不到昵称）{c['url'][-12:]}")
                continue
            bio = prof.get("bio") or ""
            titles = prof.get("work_titles") or []
            hits = [x for x in aliases if x in (name + " " + bio)] if aliases else ["-"]
            # 内容相关度：作品标题里出现行业词的比例
            hit_titles = [t for t in titles if any(x in t for x in aliases)] if aliases else []
            ratio = len(hit_titles) / len(titles) if titles else 0
            fans = parse_count(prof.get("follower"))
            score = 0
            if any(x in name for x in aliases):
                score += 40
            if hits and not any(x in name for x in aliases):
                score += 15
            if re.search(r"工长|师傅|老板|设计师|施工|工地|工程|装饰|翻新|公司", name + bio):
                score += 20
            if len(name) <= 3 and name in aliases:
                score -= 30          # 名字就叫“装修公司”这类通用号
            generic = bool(re.match(r"^[^\s]{0,3}(装修|装饰|建材|美业|教培|餐饮|汽修)(公司|工程|队|达人|号)?$", name))
            if generic:
                score -= 35
            works_n = parse_count(prof.get("works"))
            if works_n is not None and works_n < 3:
                log(f"[{i}] 跳过（作品仅{works_n}条）{name}")
                continue
            if generic and ratio < 0.2:
                log(f"[{i}] 跳过（通用名且内容不相关 {ratio:.0%}）{name}")
                continue
            score += int(ratio * 30)
            if not hits and ratio < 0.15:
                log(f"[{i}] 跳过（非本行业）{name}")
                continue
            if fans is not None and fans < a.min_fans:
                continue
            if fans is not None and fans > a.max_fans:
                log(f"[{i}] 跳过（大号 {fans}）{name}")
                continue
            if score < a.min_score:
                log(f"[{i}] 跳过（相关度 {score}）{name} 作品{len(titles)} 命中{ratio:.0%}")
                continue
            results.append({
                "nickname": name, "follower": fans, "follower_raw": prof.get("follower"),
                "liked_raw": prof.get("liked"), "works_raw": prof.get("works"),
                "unique_id": prof.get("unique_id"), "ip": prof.get("ip"),
                "bio": bio, "hit": "、".join(hits) or "—",
                "score": score, "work_titles": titles[:12], "title_hit_rate": round(ratio, 2),
                "profile_url": c["url"], "source_query": c["query"], "search_title": c["title"],
                "sec_uid": c["url"].rsplit("/", 1)[-1],
            })
            log(f"[{i}] ✓ {name} 粉丝{fans} 相关度{score} 作品命中{ratio:.0%} {c['url']}")
            time.sleep(1.2)
        b.close()

    results.sort(key=lambda r: -(r["follower"] or 0))
    results = results[: a.limit]

    out = pathlib.Path(a.out) if a.out else HERE.parent / "out" / (a.industry or "custom")
    out.mkdir(parents=True, exist_ok=True)
    (out / "discovered.json").write_text(json.dumps({
        "industry": a.industry, "aliases": aliases, "queries": queries,
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "accounts": results}, ensure_ascii=False, indent=1), encoding="utf-8")

    lines = [f"# {a.industry or '自定义'}｜自动发现候选账号", "",
             f"生成时间：{time.strftime('%Y-%m-%d %H:%M')}　查询 {len(queries)} 条　候选 {len(results)} 个", "",
             "| # | 昵称 | 粉丝 | 获赞 | 抖音号 | IP | 命中词 | 主页 |", "|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(results, 1):
        lines.append(f"| {i} | {r['nickname']} | {r['follower_raw'] or '—'} | {r['liked_raw'] or '—'} | "
                     f"{r['unique_id'] or '—'} | {r['ip'] or '—'} | {r['hit']} | {r['profile_url']} |")
    lines += ["", "## 简介摘录", ""]
    for r in results:
        lines.append(f"- **{r['nickname']}**（{r['follower_raw'] or '—'}粉）：{r['bio'] or '—'}")
    (out / "候选账号清单.md").write_text("\n".join(lines), encoding="utf-8")
    log(f"DISCOVERED: {out / 'discovered.json'}  候选 {len(results)} 个")


if __name__ == "__main__":
    main()
