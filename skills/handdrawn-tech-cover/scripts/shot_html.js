const { chromium } = require('playwright-core');
// shot_html.js —— 渲染本地 HTML 并截图（CDP 只读，不占用户主窗口）
// 用法: node shot_html.js <html路径> <输出png> [宽] [高]
const path = require('path');
(async () => {
  const src = process.argv[2];
  const out = process.argv[3];
  const w = parseInt(process.argv[4] || '1280', 10);
  const h = parseInt(process.argv[5] || '720', 10);
  const b = await chromium.connectOverCDP('http://127.0.0.1:' + (process.env.CDP_PORT || '9223'));
  const ctx = b.contexts()[0];
  const pg = await ctx.newPage();
  await pg.setViewportSize({ width: w, height: h });
  const fileUrl = 'file:///' + path.resolve(src).replace(/\\/g, '/');
  await pg.goto(fileUrl, { waitUntil: 'networkidle', timeout: 60000 });
  await pg.waitForTimeout(1200);
  await pg.screenshot({ path: out, clip: { x: 0, y: 0, width: w, height: h } });
  console.log('SHOT ' + out);
  await pg.close(); process.exit(0);
})().catch(e => { console.log('ERR ' + String(e).slice(0, 400)); process.exit(1); });
