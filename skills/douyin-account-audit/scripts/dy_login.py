"""抖音扫码登录一次，把登录态留在本机 profile 目录，供后续「按行业+地域搜号」使用。

用法：
  python dy_login.py                 # 弹出可见窗口，扫码后自动检测并退出
  python dy_login.py --wait 300      # 最多等 300 秒
"""
import argparse, pathlib, sys, time

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
DEFAULT_PROFILE = pathlib.Path.home() / ".cache" / "douyin-audit" / "profile_login"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def logged_in(ctx):
    try:
        names = {c["name"] for c in ctx.cookies()}
    except Exception:
        return False
    return "sessionid" in names or "sessionid_ss" in names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wait", type=int, default=420)
    ap.add_argument("--profile-dir", default=str(DEFAULT_PROFILE))
    a = ap.parse_args()

    prof = pathlib.Path(a.profile_dir)
    prof.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            str(prof), executable_path=CHROME, headless=False, user_agent=UA,
            viewport={"width": 1280, "height": 900},
            args=["--disable-blink-features=AutomationControlled"])
        pg = ctx.pages[0] if ctx.pages else ctx.new_page()
        pg.goto("https://www.douyin.com/", wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)
        if logged_in(ctx):
            print("[login] 已处于登录态，无需扫码")
            (prof / "login_ok.txt").write_text(time.strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8")
            ctx.close()
            return

        print("[login] 请在打开的窗口里用抖音 App 扫码登录，登录成功后窗口会自动关闭", flush=True)
        (prof / "login_pending.txt").write_text(time.strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8")
        deadline = time.time() + a.wait
        while time.time() < deadline:
            time.sleep(3)
            if logged_in(ctx):
                break
        if not logged_in(ctx):
            print("[login] 超时未检测到登录态", flush=True)
            ctx.close()
            sys.exit(4)

        time.sleep(2)
        (prof / "login_ok.txt").write_text(time.strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8")
        p_ = prof / "login_pending.txt"
        if p_.exists():
            p_.unlink()
        print("[login] 登录成功，登录态已保存到", prof, flush=True)
        ctx.close()


if __name__ == "__main__":
    main()
