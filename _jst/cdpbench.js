/**
 * 用 Edge headless + CDP 测真实浏览器渲染指标。
 * 用法：node _jst/cdpbench.js <file> [label]
 */
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE = process.argv[2];
const LABEL = process.argv[3] || path.basename(FILE);
const PORT = 9333 + Math.floor(Math.random() * 200);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'edgeperf-'));

const url = 'file:///' + FILE.replace(/\\/g, '/');

const args = [
  '--headless=new',
  '--disable-gpu',
  '--no-first-run',
  '--no-default-browser-check',
  '--disable-extensions',
  `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${profile}`,
  '--window-size=1440,900',
  'about:blank',
];

const child = spawn(EDGE, args, { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function getTarget() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      const list = await r.json();
      const page = list.find(t => t.type === 'page');
      if (page && page.webSocketDebuggerUrl) return page.webSocketDebuggerUrl;
    } catch (e) { /* 还没起来 */ }
    await sleep(200);
  }
  throw new Error('CDP 未就绪');
}

function rpc(ws, id, method, params) {
  return new Promise((resolve, reject) => {
    const onMsg = raw => {
      const m = JSON.parse(raw);
      if (m.id === id) { ws.off('message', onMsg); resolve(m.result); }
    };
    ws.on('message', onMsg);
    ws.send(JSON.stringify({ id, method, params: params || {} }));
    setTimeout(() => reject(new Error('timeout ' + method)), 30000);
  });
}

(async () => {
  const wsUrl = await getTarget();
  const ws = new WebSocket(wsUrl);
  await new Promise(r => ws.on('open', r));

  let id = 0;
  const call = (m, p) => rpc(ws, ++id, m, p);

  await call('Page.enable');
  await call('Performance.enable');

  const t0 = Date.now();
  await call('Page.navigate', { url });

  // 轮询到全部卡片画完
  let firstCard = null, fullCard = null, cards = 0;
  for (let i = 0; i < 200; i++) {
    const r = await call('Runtime.evaluate', {
      expression: `(()=>{const n=document.querySelectorAll('.phone-card').length;
        const g=document.getElementById('phoneGrid');
        return JSON.stringify({n, painting:g?g.dataset.painting:'na',
          total:(window.PHONE_DATA||[]).length,
          nodes:document.getElementsByTagName('*').length});})()`,
      returnByValue: true,
    });
    const v = JSON.parse(r.result.value || '{}');
    if (v.n > 0 && firstCard === null) firstCard = Date.now() - t0;
    cards = v.n;
    if (v.total && v.n >= v.total && v.painting === '0') { fullCard = Date.now() - t0; break; }
    await sleep(30);
  }

  const met = await call('Performance.getMetrics');
  const m = Object.fromEntries(met.metrics.map(x => [x.name, x.value]));

  // 交互延迟：切换表格 + 排序
  const interact = async (expr) => {
    const t = Date.now();
    await call('Runtime.evaluate', { expression: expr, returnByValue: true });
    // 等到 painting 结束
    for (let i = 0; i < 60; i++) {
      const r = await call('Runtime.evaluate', {
        expression: `(()=>{const g=document.getElementById('phoneGrid');return g?g.dataset.painting:'na'})()`,
        returnByValue: true,
      });
      if (r.result.value === '0') break;
      await sleep(15);
    }
    return Date.now() - t;
  };
  const tableMs = await interact(`document.querySelector('[data-view="table"]').click()`);
  const sortMs = await interact(`document.querySelector('.th-sort-btn[data-sort-col="price"]').click()`);

  const out = {
    label: LABEL,
    firstCardMs: firstCard,
    fullCardMs: fullCard,
    cards,
    nodes: m.Nodes,
    jsHeapMB: +(m.JSHeapUsedSize / 1048576).toFixed(1),
    scriptMs: Math.round(m.ScriptDuration * 1000),
    layoutMs: Math.round(m.LayoutDuration * 1000),
    styleMs: Math.round(m.RecalcStyleDuration * 1000),
    taskMs: Math.round(m.TaskDuration * 1000),
    tableMs, sortMs,
    layoutCount: m.LayoutCount,
    styleCount: m.RecalcStyleCount,
  };
  console.log(JSON.stringify(out, null, 1));

  ws.close();
  child.kill();
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})().catch(e => { console.log('ERR', e.message); try { child.kill(); } catch (_) {} process.exit(1); });
