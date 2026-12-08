/**
 * 交互响应：在真实浏览器里测「点击 → 列表重绘完成」的耗时。
 * 用法：node _jst/interact.js <file>
 */
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE = process.argv[2];
const PORT = 9800 + Math.floor(Math.random() * 150);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'edgeint-'));
const child = spawn(EDGE, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-extensions', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
  '--window-size=1440,900', 'about:blank',
], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function target() {
  for (let i = 0; i < 60; i++) {
    try {
      const l = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const p = l.find(t => t.type === 'page');
      if (p) return p.webSocketDebuggerUrl;
    } catch (e) {}
    await sleep(200);
  }
  throw new Error('no cdp');
}
function rpc(ws, id, m, p) {
  return new Promise((res, rej) => {
    const on = raw => { const x = JSON.parse(raw); if (x.id === id) { ws.off('message', on); res(x.result); } };
    ws.on('message', on);
    ws.send(JSON.stringify({ id, method: m, params: p || {} }));
    setTimeout(() => rej(new Error('timeout ' + m)), 30000);
  });
}

(async () => {
  const ws = new WebSocket(await target());
  await new Promise(r => ws.on('open', r));
  let id = 0;
  const call = (m, p) => rpc(ws, ++id, m, p);
  await call('Page.enable');
  await call('Page.navigate', { url: 'file:///' + FILE.replace(/\\/g, '/') });

  // 等首屏画完
  for (let i = 0; i < 200; i++) {
    const r = await call('Runtime.evaluate', {
      expression: `(()=>{const g=document.getElementById('phoneGrid');return g?g.dataset.painting:'na'})()`,
      returnByValue: true,
    });
    if (r.result.value === '0') break;
    await sleep(30);
  }

  // 注入计时器：执行动作后等到 painting=0
  await call('Runtime.evaluate', {
    expression: `
      window.__t = (fn) => new Promise(res => {
        const g = document.getElementById('phoneGrid');
        const t0 = performance.now();
        fn();
        const tick = () => {
          if (!g || g.dataset.painting === '0') return res(Math.round(performance.now() - t0));
          requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      });
      window.__result = {};
    `,
  });

  const run = async (key, expr) => {
    const r = await call('Runtime.evaluate', {
      expression: `window.__t(()=>{${expr}}).then(v=>{window.__result['${key}']=v;return v})`,
      awaitPromise: true, returnByValue: true,
    });
    return r.result.value;
  };

  const results = {};
  results['筛选(中端影像)→27张'] = await run('a', `document.querySelector('input[name="type"][value="中端影像"]').click()`);
  results['取消筛选→442张'] = await run('b', `document.querySelector('input[name="type"][value="中端影像"]').click()`);
  results['切表格→442行'] = await run('c', `document.querySelector('[data-view="table"]').click()`);
  results['表格按价格排序'] = await run('d', `document.querySelector('.th-sort-btn[data-sort-col="price"]').click()`);
  results['切回卡片'] = await run('e', `document.querySelector('[data-view="cards"]').click()`);
  results['搜索Mate'] = await new Promise(async res => {
    const r = await call('Runtime.evaluate', {
      expression: `(()=>new Promise(res=>{const s=document.getElementById('searchInput');const g=document.getElementById('phoneGrid');
        const t0=performance.now();s.value='Mate';s.dispatchEvent(new Event('input',{bubbles:true}));
        const tick=()=>{if(g.dataset.painting==='0'&&document.querySelectorAll('.phone-card').length<442)return res(Math.round(performance.now()-t0));
          if(performance.now()-t0>3000)return res(-1);requestAnimationFrame(tick);};requestAnimationFrame(tick);}))()`,
      awaitPromise: true, returnByValue: true,
    });
    res(r.result.value);
  });

  console.log(JSON.stringify(results, null, 1));
  ws.close(); child.kill();
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})().catch(e => { console.log('ERR', e.message); try { child.kill(); } catch (_) {} process.exit(1); });
