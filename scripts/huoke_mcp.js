// huoke_mcp.js —— 把本机捞人引擎（legion 8911 + 行业包采集）挂成 MCP stdio 服务，
// 供 WorkBuddy / CodeBuddy 直接调用。零依赖（node18+ 自带 fetch）。
// 注册方式见 docs/19。工具：list_industry_packs / start_harvest / ingest_harvest / task_progress / list_leads
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const LEGION = 'F:\\cc\\products\\_dsh_home\\legion';
const WORKER = 'F:\\cc\\products\\_dsh_home\\worker';
const OUT = 'F:\\cc\\products\\_dsh_home\\out';
const PACKS = path.join(LEGION, 'industry_packs');
const PY = 'F:\\AI漫剧生产线\\工具\\py311\\python.exe';
const NODE = process.execPath;
const BASE = 'http://127.0.0.1:8911';

function jget(url) {
  return fetch(url).then(r => r.json()).catch(e => ({ err: String(e) }));
}
function jpost(url, body) {
  return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) })
    .then(r => r.json()).catch(e => ({ err: String(e) }));
}

const TOOLS = [
  {
    name: 'list_industry_packs',
    description: '列出本机已配置的行业包（一个赛道一个包：关键词、筛选词、意向词、能卖什么）。换赛道=换包，不改代码。',
    inputSchema: { type: 'object', properties: {}, additionalProperties: false },
  },
  {
    name: 'start_harvest',
    description: '按行业包启动一轮评论捞人：建任务 → 后台跑 collect_pack.js（抖音搜索+进评论区滚动采集）→ 产出 out/pack_<id>.json。耗时约 3-8 分钟/包，跑完再调 ingest_harvest。',
    inputSchema: {
      type: 'object',
      properties: {
        pack: { type: 'string', description: '行业包 id，如 jiaju' },
        max_videos: { type: 'number', description: '每个关键词最多进几个作品，默认 2' },
        dry: { type: 'boolean', description: '只筛选不入库，用于先验证词表产出率' }
      },
      required: ['pack']
    }
  },
  {
    name: 'ingest_harvest',
    description: '把 start_harvest 产出的 pack_<id>.json 入线索库（c_leads），按行业包词表判 A/B，并打行业标签。',
    inputSchema: {
      type: 'object',
      properties: { pack: { type: 'string' }, dry: { type: 'boolean', description: '只打印判级，不写库' } },
      required: ['pack']
    }
  },
  {
    name: 'task_progress',
    description: '查捞人任务进度（c_tasks：状态/阶段/已完成/已有 A、B 数）。',
    inputSchema: { type: 'object', properties: { limit: { type: 'number' } }, additionalProperties: true }
  },
  {
    name: 'list_leads',
    description: '查线索库里的人（A 级=真有需求，B 级=值得人工看）。返回昵称/原话/等级/地区/平台/是否已私信。',
    inputSchema: {
      type: 'object',
      properties: {
        tier: { type: 'string', description: 'A / B，留空=全部' },
        limit: { type: 'number', description: '默认 20' }
      }
    }
  }
];

function packs() {
  if (!fs.existsSync(PACKS)) return [];
  return fs.readdirSync(PACKS).filter(f => f.endsWith('.json')).map(f => {
    try {
      const p = JSON.parse(fs.readFileSync(path.join(PACKS, f), 'utf8'));
      return { id: p.id || f.replace('.json', ''), name: p.name || '', customer: p.customer || '', sell: p.sell || '', keywords: p.keywords || [] };
    } catch (e) { return { id: f.replace('.json', ''), err: String(e) }; }
  });
}

async function call(name, args) {
  args = args || {};
  if (name === 'list_industry_packs') {
    const l = packs();
    return l.length ? l.map(p => `- ${p.id}｜${p.name}｜客户：${p.customer}｜可卖：${p.sell}｜词：${(p.keywords || []).join(' / ')}`).join('\n') : '（industry_packs 目录为空）';
  }
  if (name === 'start_harvest') {
    const pack = String(args.pack || '');
    if (!fs.existsSync(path.join(PACKS, pack + '.json'))) return '没有这个行业包：' + pack + '。先看 list_industry_packs。';
    const maxV = Math.max(1, Math.min(5, parseInt(args.max_videos || 2, 10)));
    const dry = !!args.dry;
    const t = await jpost(BASE + '/api/huoke/task/new', { kind: 'harvest', title: `MCP·行业包·${pack}`, payload: { pack, max_videos: maxV, dry }, total: 0 });
    const logf = path.join(OUT, `pack_${pack}.log`);
    const echo = fs.openSync(logf, 'w');
    const child = spawn(NODE, [path.join(WORKER, 'collect_pack.js'), pack, String(maxV)].concat(dry ? ['dry'] : []),
      { cwd: WORKER, detached: true, stdio: ['ignore', echo, echo], windowsHide: true });
    child.unref();
    return `已启动采集：pack=${pack} max_videos=${maxV} dry=${dry} pid=${child.pid} task_id=${t.task_id || '?'}\n日志：${logf}\n跑完（约 3-8 分钟）后调 ingest_harvest(pack="${pack}")。`;
  }
  if (name === 'ingest_harvest') {
    const pack = String(args.pack || '');
    const src = path.join(OUT, `pack_${pack}.json`);
    if (!fs.existsSync(src)) return '还没有采集结果：' + src + '。先 start_harvest 并等它跑完。';
    const out = await new Promise((res) => {
      const p = spawn(PY, [path.join(LEGION, 'pack_ingest.py'), pack].concat(args.dry ? ['--dry'] : []),
        { cwd: LEGION, windowsHide: true });
      let buf = '';
      p.stdout.on('data', d => buf += d.toString());
      p.stderr.on('data', d => buf += d.toString());
      p.on('close', () => res(buf.trim()));
    });
    return out.slice(0, 4000);
  }
  if (name === 'task_progress') {
    const r = await jget(BASE + '/api/huoke/tasks?limit=' + (parseInt(args.limit || 5, 10)));
    const rows = (r.rows || []).slice(0, 5);
    if (!rows.length) return '没有任务记录。' + (r.err ? ' err=' + r.err : '');
    return rows.map(x => `#${x.id} ${x.title}｜${x.status}｜${x.stage || '-'}｜A=${x.got_a} B=${x.got_b}｜${x.msg || ''}`).join('\n');
  }
  if (name === 'list_leads') {
    const q = '?limit=' + (parseInt(args.limit || 20, 10)) + (args.tier ? '&tier=' + encodeURIComponent(args.tier) : '');
    const r = await jget(BASE + '/api/huoke/leads' + q);
    const rows = r.rows || r.leads || [];
    if (r.err) return '读库失败：' + r.err;
    if (!rows.length) return '当前没有符合条件的线索。';
    return rows.map(x => `[${x.tier}] ${x.nickname}｜${x.ip_region || ''}｜${x.status || ''}${x.dm_state ? '/' + x.dm_state : ''}\n   ${String(x.text || '').replace(/\n/g, ' ').slice(0, 100)}`).join('\n');
  }
  throw new Error('unknown tool: ' + name);
}

// ---------------- MCP stdio ----------------
function send(obj) { process.stdout.write(JSON.stringify(obj) + '\n'); }

process.stdin.setEncoding('utf8');
let buf = '';
process.stdin.on('data', async (chunk) => {
  buf += chunk;
  const lines = buf.split('\n');
  buf = lines.pop();
  for (const line of lines) {
    const s = line.trim();
    if (!s) continue;
    let msg;
    try { msg = JSON.parse(s); } catch (e) { continue; }
    const id = msg.id;
    try {
      if (msg.method === 'initialize') {
        send({ jsonrpc: '2.0', id, result: {
          protocolVersion: '2024-11-05',
          capabilities: { tools: {} },
          serverInfo: { name: 'huoke', version: '1.0.0' }
        } });
      } else if (msg.method === 'notifications/initialized' || msg.method === 'initialized') {
        // no reply
      } else if (msg.method === 'tools/list') {
        send({ jsonrpc: '2.0', id, result: { tools: TOOLS } });
      } else if (msg.method === 'tools/call') {
        const name = msg.params && msg.params.name;
        const args = (msg.params && msg.params.arguments) || {};
        let text, isErr = false;
        try { text = await call(name, args); } catch (e) { text = 'ERR ' + String(e); isErr = true; }
        send({ jsonrpc: '2.0', id, result: { content: [{ type: 'text', text: String(text) }], isError: isErr } });
      } else if (msg.method === 'ping') {
        send({ jsonrpc: '2.0', id, result: {} });
      } else if (id !== undefined) {
        send({ jsonrpc: '2.0', id, error: { code: -32601, message: 'method not found: ' + msg.method } });
      }
    } catch (e) {
      if (id !== undefined) send({ jsonrpc: '2.0', id, error: { code: -32603, message: String(e) } });
    }
  }
});
