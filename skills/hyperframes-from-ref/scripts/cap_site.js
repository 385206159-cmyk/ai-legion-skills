// 抓自有站真实整页图（CDP 9223），用于把"录屏"塞进竖版片
const CDP = 'http://127.0.0.1:9223';
const fs = require('fs');

async function newTab(url) {
  const r = await fetch(`${CDP}/json/new?url=${encodeURIComponent(url)}`, { method: 'PUT' });
  return await r.json();
}
async function closeTab(id) {
  await fetch(`${CDP}/json/close/${id}`).catch(() => {});
}

function conn(wsUrl) {
  return new Promise((res, rej) => {
    const ws = new WebSocket(wsUrl);
    let id = 0;
    const pending = new Map();
    ws.onmessage = (e) => {
      const m = JSON.parse(e.data);
      if (m.id && pending.has(m.id)) {
        const { resolve, reject } = pending.get(m.id);
        pending.delete(m.id);
        m.error ? reject(new Error(JSON.stringify(m.error))) : resolve(m.result);
      }
    };
    ws.onerror = (e) => rej(new Error('ws error'));
    ws.onopen = () => res({
      send(method, params = {}) {
        const mid = ++id;
        ws.send(JSON.stringify({ id: mid, method, params }));
        return new Promise((resolve, reject) => pending.set(mid, { resolve, reject }));
      },
      close() { ws.close(); }
    });
  });
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function shot(url, out, opts = {}) {
  const tab = await newTab('about:blank');
  const c = await conn(tab.webSocketDebuggerUrl);
  await c.send('Page.enable');
  await c.send('Emulation.setDeviceMetricsOverride', {
    width: opts.w || 1440, height: opts.h || 900, deviceScaleFactor: 1, mobile: false,
  });
  await c.send('Page.navigate', { url });
  await sleep(opts.wait || 3500);
  const h = await c.send('Runtime.evaluate', {
    expression: 'Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)',
    returnByValue: true,
  });
  const full = Math.min(h.result.value, 6000);
  const cap = await c.send('Page.captureScreenshot', {
    format: 'jpeg', quality: 88,
    clip: { x: 0, y: 0, width: opts.w || 1440, height: full, scale: 1 },
    captureBeyondViewport: true,
  });
  fs.writeFileSync(out, Buffer.from(cap.data, 'base64'));
  console.log(`${out} full=${full}`);
  c.close();
  await closeTab(tab.id);
}

(async () => {
  const dir = 'F:/cc/products/_dsh_home/out/site_src';
  fs.mkdirSync(dir, { recursive: true });
  await shot('https://www.youxinshop.com', `${dir}/home.jpg`);
  await sleep(500);
  await shot('https://www.youxinshop.com/#cases', `${dir}/cases.jpg`, { wait: 3000 });
  await sleep(500);
  await shot('https://www.youxinshop.com/#price', `${dir}/price.jpg`, { wait: 3000 });
  console.log('done');
})().catch((e) => { console.error('FAIL', e.message); process.exit(1); });
