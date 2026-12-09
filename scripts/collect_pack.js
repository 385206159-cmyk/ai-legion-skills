// collect_pack.js —— 行业包版评论采集（换赛道=换包，不改代码）
// 用法：node collect_pack.js <pack_id> [maxVideos] [dry]
// 依赖：worker/node_modules/playwright-core，Edge CDP 9223（已登录业务号）
// 产出：F:\cc\products\_dsh_home\out\pack_<id>.json  {pack, log[], videos:[{video, hits[]}]}
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright-core');
const { getWorkPage } = require('./_page');

const PACK_DIR = 'F:\\cc\\products\\_dsh_home\\legion\\industry_packs';
const OUT_DIR = 'F:\\cc\\products\\_dsh_home\\out';

const FIX = /^(分享|回复|收藏|点赞|展开\d+条回复|收起|作者|置顶|\.\.\.|·|赞|\d+|作者赞过)$/;

function pickPack(id) {
  const f = path.join(PACK_DIR, id + '.json');
  if (!fs.existsSync(f)) throw new Error('没有行业包: ' + f);
  const p = JSON.parse(fs.readFileSync(f, 'utf8'));
  if (!p.keywords || !p.keywords.length) throw new Error('行业包缺 keywords');
  return p;
}

function heat(t) {
  let best = 0;
  const ms = (t || '').match(/\d+(?:\.\d+)?\s*(?:万|w|W)?/g) || [];
  for (const s of ms) {
    let v = parseFloat(s);
    if (/万|w|W/.test(s)) v *= 10000;
    if (v > best) best = v;
  }
  return best;
}

(async () => {
  const packId = process.argv[2] || 'jiaju';
  const maxV = parseInt(process.argv[3] || '3', 10);
  const dry = process.argv[4] === 'dry';
  const pack = pickPack(packId);
  const CORE = new RegExp(pack.core);
  const NEED = new RegExp(pack.need);
  const NOISE = new RegExp(pack.noise);
  const EXCL = new RegExp((pack.intent_exclude || []).join('|') || 'a^');
  // speaker_noise：昵称本身就是同行/卖课的（做资料分发、招生、代运营），其评论一律不要
  const SNP = new RegExp(pack.speaker_noise || 'a^');

  const b = await chromium.connectOverCDP('http://127.0.0.1:' + (process.env.CDP_PORT || '9223'));
  const ctx = b.contexts()[0];
  const pg = await getWorkPage(ctx);
  const log = [];
  const out = { pack: pack.id, name: pack.name, at: new Date().toISOString(), kw: [], videos: [] };

  for (const kw of pack.keywords) {
    const rec = { kw, hits: 0, picked: 0, videos: [] };
    log.push('==== KW ' + kw);
    try {
      await pg.goto('https://www.douyin.com/search/' + encodeURIComponent(kw) + '?type=video',
        { waitUntil: 'domcontentloaded', timeout: 60000 });
      await pg.waitForTimeout(3500);
      for (let i = 0; i < 6; i++) { await pg.mouse.wheel(0, 1400); await pg.waitForTimeout(1200); }
      const vids = await pg.evaluate(() => {
        const out = {};
        Array.from(document.querySelectorAll('a[href*="/video/"]')).forEach(a => {
          const m = a.href.match(/\/video\/(\d+)/); if (!m) return;
          const card = a.closest('li') || a.parentElement;
          out[m[1]] = (card && card.innerText || '').replace(/\s+/g, ' ').slice(0, 150);
        });
        return Object.entries(out).map(([id, t]) => ({ id, t }));
      });
      const picked = vids.filter(v => CORE.test(v.t) && !NOISE.test(v.t) && v.t.length > 8)
        .sort((a, b) => heat(b.t) - heat(a.t)).slice(0, maxV);
      log.push('hits=' + vids.length + ' picked=' + picked.length);
      rec.picked = picked.length;

      for (const v of picked) {
        try {
          await pg.goto('https://www.douyin.com/video/' + v.id, { waitUntil: 'domcontentloaded', timeout: 60000 });
          await pg.waitForTimeout(3200);
          const cpos = await pg.evaluate(() => {
            const el = document.querySelector('[data-e2e="comment-list"]') ||
              document.querySelector('.comment-mainContent') ||
              document.querySelector('[class*="commentList"]');
            if (!el) return null;
            const r = el.getBoundingClientRect();
            return { x: Math.round(r.left + r.width / 2), y: Math.round(r.top + 80) };
          });
          if (cpos) {
            await pg.mouse.move(cpos.x, cpos.y);
            for (let i = 0; i < 12; i++) { await pg.mouse.wheel(0, 1000); await pg.waitForTimeout(1000); }
          } else {
            for (let i = 0; i < 8; i++) { await pg.mouse.wheel(0, 900); await pg.waitForTimeout(800); }
          }
          const detailed = await pg.evaluate(() => {
            const els = Array.from(document.querySelectorAll('[data-e2e="comment-item"]'));
            return els.map(e => {
              const a = e.querySelector('a[href*="/user/"]');
              return { t: (e.innerText || '').split('\n').map(s => s.trim()).filter(Boolean), link: a ? a.getAttribute('href') : '' };
            });
          });
          const parsed = detailed.map(d => {
            const t = d.t.filter(Boolean);
            if (t.length < 2) return null;
            const nick = t[0];
            let link = d.link || '';
            if (link.startsWith('//')) link = 'https:' + link;
            const rest = t.slice(1).filter(s => !FIX.test(s) && !s.includes('分享'));
            let region = '', created = '';
            const isTime = s => /^(刚刚|\d+分钟前|\d+小时前|今天|昨天|\d+天前|\d+周前|\d+月前|\d+年前|\d{2}-\d{2}|\d{4}-\d{2}-\d{2})/.test((s || '').trim());
            const idx = rest.findIndex(s => /·/.test(s) && /(前|刚刚|昨天|今天|\d{2}-\d{2})/.test(s));
            let bodyLines = rest;
            if (idx >= 0) {
              // 抖音两处格式都有：「时间·地区」与「地区·时间」，按 isTime 判谁是谁
              const parts = rest[idx].split('·').map(s => s.trim());
              const a = parts[0] || '', b = parts.slice(1).join('·').trim();
              if (isTime(a) && !isTime(b)) { created = a; region = b; }
              else if (isTime(b) && !isTime(a)) { created = b; region = a; }
              else { created = a; region = b; }
              bodyLines = rest.filter((_, i) => i !== idx);
            } else {
              // 兜底：时间常常是单独一行（无·），此前没识别，导致「3年前」混进正文
              const ti = rest.findIndex(s => isTime(s) && /(前|刚刚|昨天|今天|\d{2}-\d{2})/.test(s));
              if (ti >= 0) { created = rest[ti].trim(); bodyLines = rest.filter((_, i) => i !== ti); }
            }
            const text = bodyLines.join(' ').replace(/\s+/g, ' ').trim();
            if (!text || text.length < 2) return null;
            // 时效过滤：只收最近 6 个月内的评论。"2年前/3年前/4年前"是老线索，捞上来早凉了（2026-12-09 实测发现）
            if (/年前/.test(created)) return null;
            const mo = created.match(/^(\d+)月前$/);
            if (mo && parseInt(mo[1], 10) > 6) return null;
            if (/^\d{4}-\d{2}-\d{2}/.test(created)) {
              const d = new Date(created.replace(/-/g, '/'));
              if (d.getTime() < Date.now() - 180 * 864e5) return null;
            }
            const uid = (link.match(/\/user\/([A-Za-z0-9_\-]+)/) || [])[1] || nick;
            return { cid: v.id + '_' + uid + '_' + text.length, text, nickname: nick, user_id: uid, user_link: link, likes: 0, replies: 0, region, created };
          }).filter(Boolean);

          const hits = parsed.filter(p => NEED.test(p.text) && !EXCL.test(p.text)
            && !NOISE.test(p.nickname) && !SNP.test(p.nickname));
          log.push(`video ${v.id} comments=${parsed.length} need=${hits.length} title=${v.t.slice(0, 36)}`);
          rec.hits += hits.length;
          if (hits.length) {
            out.videos.push({
              video: { platform: 'douyin', native_id: v.id, title: v.t.slice(0, 80), author: '', url: 'https://www.douyin.com/video/' + v.id, comment_count: parsed.length, cover: '', published: '' },
              keyword: kw, hits
            });
            rec.videos.push({ id: v.id, title: v.t.slice(0, 40), comments: parsed.length, hits: hits.length });
            if (dry) hits.slice(0, 6).forEach(p => log.push('  HIT: ' + p.nickname + ' | ' + p.text.slice(0, 80)));
          }
          await pg.waitForTimeout(2500 + Math.floor(Math.random() * 3500));
        } catch (e) {
          log.push('video ' + v.id + ' ERR ' + String(e).slice(0, 100));
        }
      }
    } catch (e) {
      log.push('KW ' + kw + ' ERR ' + String(e).slice(0, 120));
    }
    out.kw.push(rec);
  }

  const f = path.join(OUT_DIR, 'pack_' + pack.id + '.json');
  fs.writeFileSync(f, JSON.stringify(out, null, 1), 'utf8');
  console.log(log.join('\n'));
  console.log('WROTE ' + f + ' videos=' + out.videos.length + ' hits=' + out.kw.reduce((s, r) => s + r.hits, 0));

  // 收尾：通知工作台（8912）自动入库并结束任务；服务不在就跑完就退出，结果留在 json 里可手动 ingest
  if (!dry) {
    try {
      const tid = parseInt(process.env.DESK_TASK || '0', 10);
      const r = await fetch('http://127.0.0.1:8912/api/huoke/ingest', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ pack: pack.id, task_id: tid })
      });
      console.log('INGEST ' + (await r.text()).slice(0, 300));
    } catch (e) { console.log('INGEST SKIP ' + String(e).slice(0, 120)); }
  }
  process.exit(0);
})();
