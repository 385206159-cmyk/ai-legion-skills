#!/usr/bin/env python3
"""抖音账号采集：把主页链接 / 作品链接 / 短链 → 账号作品清单 + 头部作品评论 + 视频文件。

不依赖登录：他人主页与作品页免登录可读，接口签名由页面自身 JS 计算，我们只拦截响应。
登录态只影响「搜索抖音号」这一步，所以输入优先用主页链接（App 里 分享主页 → 复制链接）。

用法：
  python dy_collect.py "https://www.douyin.com/user/MS4w..." --out work_dir --want 12
  python dy_collect.py "https://v.douyin.com/xxx/" --out work_dir --want 12 --comments 3
"""
from __future__ import annotations

import argparse, json, os, pathlib, re, subprocess, sys, time, urllib.request

sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright  # noqa: E402

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# 复用页面自己的签名参数翻评论页（a_bogus 由页面生成，服务端接受改 count/cursor）
COMMENT_FETCH = """async ({u, cursor}) => {
    const r = await fetch(u, {credentials: 'include'});
    const t = await r.text();
    try { const d = JSON.parse(t);
        return {list: d.comments || [], more: d.has_more, cursor: d.cursor}; }
    catch (e) { return {list: [], more: 0, cursor: 0, err: t.slice(0, 80)}; }
}"""


def log(msg):
    print(msg, flush=True)


def resolve_short(url: str) -> str:
    """跟随 v.douyin.com 短链跳转，拿到最终地址（不下载页面）。"""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.geturl()


def norm_aweme(it: dict) -> dict:
    st = it.get("statistics") or {}
    v = it.get("video") or {}
    au = it.get("author") or {}
    cover = ((v.get("cover") or {}).get("url_list") or [None])[0]
    play = ((v.get("play_addr") or {}).get("url_list") or [None])[0]
    return {
        "aweme_id": it.get("aweme_id"),
        "desc": it.get("desc") or "",
        "create_time": it.get("create_time"),
        "duration_ms": v.get("duration"),
        "digg": st.get("digg_count") or 0,
        "comment": st.get("comment_count") or 0,
        "share": st.get("share_count") or 0,
        "collect": st.get("collect_count") or 0,
        "play": st.get("play_count") or 0,
        "cover": cover,
        "play_url": play,
        "author": {"sec_uid": au.get("sec_uid"), "nickname": au.get("nickname"),
                   "unique_id": au.get("unique_id"), "follower": au.get("follower_count")},
        "url": f"https://www.douyin.com/video/{it.get('aweme_id')}",
        "tags": [t.get("hashtag_name") for t in (it.get("text_extra") or []) if t.get("hashtag_name")],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url", help="主页链接 / 作品链接 / v.douyin 短链")
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--want", type=int, default=12, help="目标作品数（按点赞取头部）")
    ap.add_argument("--comments", type=int, default=0, help="给前 N 条作品抓评论")
    ap.add_argument("--comments-per-video", type=int, default=60)
    ap.add_argument("--profile-dir", default=str(pathlib.Path.home() / ".cache/douyin-audit/profile"))
    ap.add_argument("--show", action="store_true", help="显示浏览器窗口（默认 headless）")
    ap.add_argument("--chrome", default=CHROME)
    a = ap.parse_args()

    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "videos").mkdir(exist_ok=True)
    url = a.url.strip()
    if "v.douyin.com" in url:
        url = resolve_short(url)
        log(f"[resolve] 短链 -> {url[:80]}")

    posts, comments, detail = [], [], {}
    first_comment_url = []
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            a.profile_dir, headless=not a.show, executable_path=a.chrome,
            user_agent=UA, viewport={"width": 1440, "height": 900}, locale="zh-CN")

        def hook(page):
            def on_resp(r):
                u = r.url
                if "/aweme/v1/web/aweme/post/" in u:
                    try:
                        d = r.json()
                        for it in (d.get("aweme_list") or []):
                            posts.append(norm_aweme(it))
                    except Exception:
                        pass
                elif "/aweme/v1/web/comment/list/" in u:
                    if not first_comment_url:
                        first_comment_url.append(u)
                    try:
                        d = r.json()
                        for c in (d.get("comments") or []):
                            comments.append({
                                "aweme_id": c.get("aweme_id"),
                                "text": c.get("text") or "",
                                "digg": c.get("digg_count") or 0,
                                "reply_comment_total": c.get("reply_comment_total") or 0,
                                "ip_label": c.get("ip_label") or "",
                                "create_time": c.get("create_time"),
                            })
                    except Exception:
                        pass
                elif "/aweme/v1/web/aweme/detail/" in u:
                    try:
                        d = r.json()
                        if d.get("aweme_detail"):
                            detail.update(norm_aweme(d["aweme_detail"]))
                    except Exception:
                        pass
            page.on("response", on_resp)
        ctx.on("page", hook)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        hook(page)

        # 1) 解析到主页：作品页的作者区有 a[href*=/user/]，比点击可靠
        if "/user/" not in url:
            page.goto(url, wait_until="domcontentloaded", timeout=90000)
            time.sleep(6)
            href = ""
            try:
                href = page.eval_on_selector('[data-e2e="user-info"] a[href*="/user/"]', "e=>e.href")
            except Exception:
                pass
            if not href:
                try:
                    href = page.eval_on_selector('[data-e2e="user-info"] a', "e=>e.href")
                except Exception:
                    href = ""
            if href:
                target0 = re.sub(r"^/\*", "https://", href).replace("https://https://", "https://")
                page.goto(target0.split("?")[0], wait_until="domcontentloaded", timeout=60000)
                time.sleep(2)
        target = page.url if "/user/" in page.url else url
        m = re.search(r"/user/(MS4[^/?#]+)", target)
        if not m:
            log(f"[fail] 无法解析到主页：{page.url}")
            return 2
        sec_uid = m.group(1)
        log(f"[account] {sec_uid}")

        # 2) 主页滚动采集作品
        page.goto(target, wait_until="domcontentloaded", timeout=90000)
        time.sleep(5)
        for i in range(14):
            if len(posts) >= a.want * 2:
                break
            page.mouse.wheel(0, 1400)
            time.sleep(1.6)
        if not posts:
            log("[fail] 没有拦到 aweme/post 接口，可能是登录墙或风控")
            return 3

        head = posts[0]["author"]
        # 主页 DOM 里的公开资料（接口不一定给 unique_id / 粉丝数）
        prof = {}
        try:
            prof = page.evaluate("""() => {
                const t = (document.body.innerText || '').replace(/\\s+/g, ' ');
                const g = (k) => { const m = t.match(new RegExp(k + '\\\\s*([0-9.]+(?:万|亿)?)')); return m ? m[1] : null; };
                const uid = t.match(/抖音号[:：]\\s*([A-Za-z0-9_.-]+)/);
                return {follower: g('粉丝'), liked: g('获赞'), works: g('作品'),
                        unique_id: uid ? uid[1] : null,
                        nickname: (document.querySelector('[data-e2e="user-info"]') || {}).innerText || null};
            }""")
        except Exception:
            prof = {}
        acct = {
            "sec_uid": sec_uid, "nickname": head.get("nickname"),
            "unique_id": (prof.get("unique_id") or head.get("unique_id")),
            "follower": prof.get("follower") or head.get("follower"),
            "liked": prof.get("liked"), "works_count": prof.get("works"),
            "profile_url": target.split("?")[0], "fetched_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "works": posts,
        }
        (a.out / "account.json").write_text(json.dumps(acct, ensure_ascii=False, indent=1), encoding="utf-8")
        log(f"[works] {len(posts)} 条，账号：{head.get('nickname')}，抖音号 {acct['unique_id']}，粉丝 {acct['follower']}")

        # 3) 头部作品评论：先抓页面首屏接口 URL（含 a_bogus 签名），再用页面会话分页翻
        if a.comments > 0:
            top = sorted(posts, key=lambda x: x["digg"], reverse=True)[: a.comments]
            for w in top:
                comments[:] = []
                page.goto(w["url"], wait_until="domcontentloaded", timeout=90000)
                time.sleep(4)
                if not comments:
                    page.mouse.wheel(0, 900)
                    time.sleep(2.5)
                base = first_comment_url[0] if first_comment_url else ""
                if base:
                    cursor = 0
                    while len(comments) < a.comments_per_video and cursor < 1000:
                        chunk = page.evaluate(COMMENT_FETCH, {
                            "u": base.replace("count=5", "count=50").replace("cursor=0", f"cursor={cursor}"),
                            "cursor": cursor})
                        if not chunk or not chunk.get("list"):
                            break
                        for c in chunk["list"]:
                            comments.append({
                                "aweme_id": c.get("aweme_id"),
                                "text": c.get("text") or "",
                                "digg": c.get("digg_count") or 0,
                                "reply_comment_total": c.get("reply_comment_total") or 0,
                                "ip_label": c.get("ip_label") or "",
                                "create_time": c.get("create_time"),
                            })
                        if not chunk.get("more"):
                            break
                        cursor = chunk.get("cursor") or (cursor + 50)
                        time.sleep(0.6)
                first_comment_url[:] = []
                w["comments"] = list(comments[: a.comments_per_video])
                log(f"[comments] {w['aweme_id']} {len(w['comments'])} 条")
                time.sleep(1.2)
        (a.out / "account.json").write_text(json.dumps(acct, ensure_ascii=False, indent=1), encoding="utf-8")
        cookies = "; ".join(f"{c['name']}={c['value']}" for c in ctx.cookies() if "douyin" in c["domain"])
        ctx.close()

    # 4) 下载头部视频：走接口给的 play_addr 直链 + cookie/referer（yt-dlp 现在要求登录态）
    top = sorted(posts, key=lambda x: x["digg"], reverse=True)[: a.want]
    for w in top:
        dst = a.out / "videos" / f"{w['aweme_id']}.mp4"
        if dst.exists() and dst.stat().st_size > 200000:
            continue
        src = w.get("play_url")
        if not src:
            log(f"[dl-skip] {w['aweme_id']} 无 play_addr")
            continue
        try:
            req = urllib.request.Request(src, headers={
                "User-Agent": UA, "Referer": "https://www.douyin.com/",
                "Cookie": cookies, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=120) as r, open(dst, "wb") as f:
                while True:
                    buf = r.read(1 << 20)
                    if not buf:
                        break
                    f.write(buf)
        except Exception as e:
            log(f"[dl-fail] {w['aweme_id']} {type(e).__name__} {str(e)[:60]}")
            if dst.exists():
                dst.unlink()
            continue
        log(f"[dl] {w['aweme_id']} {dst.stat().st_size // 1024} KB")
    log("[done]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
