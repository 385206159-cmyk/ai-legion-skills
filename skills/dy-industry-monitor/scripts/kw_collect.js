// kw_collect.js —— 只读采集抖音站内搜索结果卡片（标题/作者/点赞/链接）
const { chromium } = require('playwright-core');
const fs = require('fs');

function parseCount(t) {
  if (!t) return 0;
  const m = String(t).replace(/\s/g, '').match(/([\d.]+)(万|w|W|亿)?/);
  if (!m) return 0;
  let n = parseFloat(m[1]);
  if (m[2] === '万' || m[2] === 'w' || m[2] === 'W') n *= 10000;
  if (m[2] === '亿') n *= 100000000;
  return Math.round(n);
}

(async () => {
  const kws = process.argv.slice(2);
  const out = { ok: false, at: new Date().toISOString(), kw: {} };
  let b, pg;
  try {
    b = await chromium.connectOverCDP('http://127.0.0.1:9223');
    const pages = b.contexts()[0].pages();
    pg = pages.find(p => /douyin\.com/.test(p.url())) || pages[0];
  } catch (e) {
    console.log(JSON.stringify({ err: 'CDP_' + String(e.message).slice(0, 80) }));
    process.exit(0);
  }

  async function grab(kw, warm) {
    await pg.goto('https://www.douyin.com/search/' + encodeURIComponent(kw) + '?type=video', {
      waitUntil: 'domcontentloaded', timeout: 60000,
    });
    await pg.waitForTimeout(warm ? 10000 : 7000);
    for (let i = 0; i < 4; i++) {
      await pg.mouse.wheel(0, 900);
      await pg.waitForTimeout(1800);
    }
    const raw = await pg.evaluate(() => {
      const seen = new Map();
      document.querySelectorAll('a[href*="/video/"]').forEach((a) => {
        const m = a.getAttribute('href').match(/\/video\/(\d+)/);
        if (!m) return;
        const id = m[1];
        if (seen.has(id)) return;
        let box = a, txt = '';
        for (let k = 0; k < 6 && box.parentElement; k++) {
          box = box.parentElement;
          const t = (box.innerText || '').trim();
          if (t.length > 12) { txt = t; if (t.split('\n').length >= 2) break; }
        }
        seen.set(id, { id, href: 'https://www.douyin.com/video/' + id, text: txt.slice(0, 200) });
      });
      return Array.from(seen.values());
    });
    const login = await pg.evaluate(() => /扫码登录|登录后查看|请登录/.test(document.body.innerText || ''));
    return { raw, login };
  }

  for (const kw of kws) {
    const items = [];
    try {
      let r = await grab(kw, false);
      // 连续搜索后抖音经常不再渲染结果：清一次标签页状态再重试一轮
      if (r.raw.length === 0) {
        await pg.goto('about:blank');
        await pg.waitForTimeout(2500);
        r = await grab(kw, true);
      }
      if (r.raw.length === 0) {
        await pg.reload({ waitUntil: 'domcontentloaded', timeout: 60000 }).catch(() => {});
        await pg.waitForTimeout(9000);
        for (let i = 0; i < 4; i++) { await pg.mouse.wheel(0, 900); await pg.waitForTimeout(1800); }
        const raw2 = await pg.evaluate(() => {
          const seen = new Map();
          document.querySelectorAll('a[href*="/video/"]').forEach((a) => {
            const m = a.getAttribute('href').match(/\/video\/(\d+)/);
            if (!m || seen.has(m[1])) return;
            let box = a, txt = '';
            for (let k = 0; k < 6 && box.parentElement; k++) {
              box = box.parentElement;
              const t = (box.innerText || '').trim();
              if (t.length > 12) { txt = t; if (t.split('\n').length >= 2) break; }
            }
            seen.set(m[1], { id: m[1], href: 'https://www.douyin.com/video/' + m[1], text: txt.slice(0, 200) });
          });
          return Array.from(seen.values());
        });
        r = { raw: raw2, login: r.login };
      }
      out.kw[kw] = { login: r.login, count: r.raw.length, items: r.raw };
      items.push(...r.raw);
    } catch (e) {
      out.kw[kw] = { err: String(e.message).slice(0, 120), items: [] };
    }
  }
  fs.writeFileSync(
    process.env.KWOUT || 'F:/cc/products/_dsh_home/out/kw_raw.json',
    JSON.stringify(out, null, 1)
  );
  console.log('kws=' + kws.length + ' sizes=' + kws.map(k => (out.kw[k].count || 0)).join(','));
  process.exit(0);
})();
