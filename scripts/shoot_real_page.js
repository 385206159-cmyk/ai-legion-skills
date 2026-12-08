// 真实页面录制：用 playwright-core + 本机 Chrome 逐帧截取（滚动驱动，帧间确定性）
const { chromium } = require('playwright-core');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const PAGE = 'file:///F:/cc/products/_dsh_home/out/screen/index.html';
const OUT = 'F:\\cc\\products\\_dsh_home\\out\\screen\\frames';

const SHOTS = [
  { id: 'A', w: 1440, h: 900, dpr: 1, sec: 5.5, from: 0, to: 250 },
  { id: 'B', w: 1440, h: 900, dpr: 1, sec: 6.0, from: 620, to: 1010, hover: true },
  { id: 'C', w: 1440, h: 900, dpr: 1, sec: 7.0, from: 1740, to: 2300 },
  { id: 'D', w: 390, h: 844, dpr: 2, sec: 5.5, from: 0, to: 300 },
];

const FPS = 30;

function easeInOut(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }

(async () => {
  const browser = await chromium.launch({
    executablePath: CHROME,
    headless: true,
    args: ['--disable-lcd-text', '--force-color-profile=srgb', '--hide-scrollbars'],
  });
    for (const s of SHOTS) {
    if (process.argv[2] && s.id !== process.argv[2]) continue;    const dir = path.join(OUT, s.id);
    fs.rmSync(dir, { recursive: true, force: true });
    fs.mkdirSync(dir, { recursive: true });
    const page = await browser.newPage({ viewport: { width: s.w, height: s.h }, deviceScaleFactor: s.dpr });
    await page.goto(PAGE, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts && document.fonts.ready);
    await page.waitForTimeout(600);
    const n = Math.round(s.sec * FPS);
    const t0 = Date.now();
    for (let i = 0; i < n; i++) {
      const t = i / (n - 1);
      const y = s.from + (s.to - s.from) * easeInOut(t);
      await page.evaluate((yy) => window.__setScroll(yy), y);
      if (s.hover) {
        const mx = 20 + 60 * t;
        const my = 10 + 30 * Math.sin(t * Math.PI);
        await page.evaluate(([a, b]) => window.__hoverCard(1, a, b), [mx, my]);
      }
      const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
      fs.writeFileSync(path.join(dir, String(i).padStart(4, '0') + '.jpg'), buf);
    }
    const dt = (Date.now() - t0) / 1000;
    console.log(`${s.id}: ${n} frames in ${dt.toFixed(1)}s  (${(n / dt).toFixed(1)} fps)`);
    await page.close();
  }
  await browser.close();
})();





