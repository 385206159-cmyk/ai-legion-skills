// dl_dy.js <videoUrl> <outPath>
// 连 CDP 9223，新开标签拿抖音视频直链并下载（不登录、不改账号）
const { chromium } = require('playwright-core');
const fs = require('fs');

const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36 Edg/158.0.0.0';

(async () => {
  const pageUrl = process.argv[2];
  const outPath = process.argv[3];
  if (!pageUrl || !outPath) { console.log('usage: node dl_dy.js <url> <out>'); process.exit(2); }

  const browser = await chromium.connectOverCDP('http://127.0.0.1:9223');
  const ctx = browser.contexts()[0];
  const page = await ctx.newPage();
  const hits = new Set();
  page.on('request', (r) => {
    const u = r.url();
    if (u.includes('.mp4') || u.includes('douyinvod') || u.includes('/video/tos/')) hits.add(u);
  });

  try {
    await page.goto(pageUrl, { waitUntil: 'domcontentloaded', timeout: 40000 });
  } catch (e) { console.log('goto_warn ' + e.message); }

  // 触发播放
  try {
    await page.click('video, .xg-video-container', { timeout: 8000 });
  } catch (e) {}
  await page.waitForTimeout(9000);

  const vids = await page.evaluate(() => Array.from(document.querySelectorAll('video')).map(v => ({
    src: v.currentSrc || v.src, dur: v.duration, w: v.videoWidth, h: v.videoHeight,
  })));
  console.log('pagesrc ' + JSON.stringify(vids).slice(0, 800));
  console.log('hits ' + hits.size);

  // 选一条：优先带 mp4 且不是 m3u8
  const list = Array.from(hits).filter(u => !u.includes('.m3u8'));
  list.sort((a, b) => b.length - a.length);
  if (!list.length) {
    console.log('NO_MEDIA_HIT');
    await page.close();
    await browser.close().catch(() => {});
    process.exit(3);
  }
  const target = list[0];
  console.log('target ' + target.slice(0, 300));

  const res = await fetch(target, {
    headers: { 'User-Agent': UA, Referer: 'https://www.douyin.com/', Range: 'bytes=0-' },
  });
  console.log('http ' + res.status + ' type ' + (res.headers.get('content-type') || ''));
  if (!res.ok) { await page.close(); await browser.close().catch(() => {}); process.exit(4); }
  const buf = Buffer.from(await res.arrayBuffer());
  fs.writeFileSync(outPath, buf);
  console.log('SAVED ' + outPath + ' bytes=' + buf.length);

  await page.close();
  await browser.close().catch(() => {});
})().catch((e) => { console.log('FATAL ' + e.message); process.exit(1); });
