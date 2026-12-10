// 360 搜索（so.com）单轮抓取：node geo_bench_so.js <qfile> <tag> <from> <to>
// 记录前 8 条结果「展示域名」（360 首页链接是跳转串，用 citeurl 的域名，真实可核）
const fs = require("fs");
const { chromium } = require("playwright-core");
const OUT = "F:\\cc\\products\\_dsh_home\\out\\geo_bench";
const QFILE = process.argv[2];
const TAG = process.argv[3];
const FROM = +(process.argv[4] || 1);
const TO = +(process.argv[5] || 999);
const LOG = OUT + `\\results_so_${TAG}.jsonl`;

const done = new Set();
if (fs.existsSync(LOG)) {
  for (const line of fs.readFileSync(LOG, "utf8").split(/\r?\n/)) {
    if (!line.trim()) continue;
    try { const r = JSON.parse(line); if (!r.error && (r.count || 0) > 0) done.add(r.n); } catch (e) {}
  }
}
const qs = [];
for (const line of fs.readFileSync(QFILE, "utf8").split(/\r?\n/)) {
  const m = line.match(/^(\d+)[.、]\s*(.+)$/);
  if (m) qs.push({ n: +m[1], q: m[2].trim() });
}

(async () => {
  const todo = qs.filter((x) => x.n >= FROM && x.n <= TO && !done.has(x.n)).sort((a, b) => a.n - b.n);
  console.log(`${TAG} so 待跑:`, todo.length);
  const b = await chromium.connectOverCDP("http://127.0.0.1:9223");
  // 复用现有 context 的页面：360 的清关 cookie 存在这个 profile 里，
  // newContext 会变成干净会话，每题都掉回验证码（2026-12-10 实测）。
  const ctx = b.contexts()[0];
  const existing = ctx.pages();
  // 只认 360 自己的页；没有就新开一个。别的标签（抖音等）不要劫持。
  let pg = existing.find((p) => /so\.com/.test(p.url()));
  if (!pg) { pg = await ctx.newPage(); }
  let empty = 0;
  // 节奏：360 对连续快速请求极其敏感（2026-12-10 实测 2.6 秒/题连续 3 题就弹滑块），
  // 改成每题之间 9–16 秒随机停顿，并在每次跳转前先看上一页有没有掉回验证码。
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const captcha = async () => {
    const u = pg.url();
    if (/qcaptcha|captcha/i.test(u)) return true;
    const t = await pg.evaluate(() => document.body.innerText.slice(0, 400)).catch(() => "");
    return /访问异常|请输入验证码|拖动滑块|完成验证|安全验证/.test(t);
  };
  for (const item of todo) {
    if (await captcha()) {
      console.log("CAPTCHA 命中：请人工过掉，最多等 120 秒");
      for (let i = 0; i < 12; i++) {
        await sleep(10000);
        if (!(await captcha())) { console.log("已恢复，继续"); break; }
        if (i === 11) { console.log("ABORT 验证码未过"); process.exit(3); }
      }
    }
    let doms = [], err = "";
    try {
      await pg.goto("https://www.so.com/s?q=" + encodeURIComponent(item.q), { waitUntil: "domcontentloaded", timeout: 45000 });
      await pg.waitForTimeout(3200);
      doms = await pg.evaluate(() => {
        const out = [];
        for (const li of Array.from(document.querySelectorAll("li.res-list"))) {
          const a = li.querySelector("h3 a");
          if (!a) continue;
          const cite = li.querySelector(".citeurl, cite, .res-linkinfo cite");
          if (!cite) continue;
          const d = cite.textContent.trim().split(/\s/)[0].replace(/^https?:\/\//, "").replace(/\/.*$/, "").toLowerCase();
          if (d && /\./.test(d) && !/^ai\.so\.com$/.test(d)) out.push(d);
        }
        return out;
      });
    } catch (e) { err = String(e).slice(0, 120); }
    const uniq = Array.from(new Set(doms)).slice(0, 8);
    const row = { n: item.n, q: item.q, eng: "so", tag: TAG, at: new Date().toISOString(), error: err, count: uniq.length, top: uniq, self_hit: uniq.some((d) => /youxinshop|youxindev/.test(d)) };
    fs.appendFileSync(LOG, JSON.stringify(row) + "\n", "utf8");
    console.log(`#${row.n} n=${row.count} ${err}`);
    if (uniq.length === 0) { console.log("空结果即停（多为触发验证或该题无结果）"); break; }
    await sleep(9000 + Math.floor(Math.random() * 7000));
  }
  console.log(TAG, "so done");
  process.exit(0);
})();
