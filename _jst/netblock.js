/**
 * 弱网/受限网络模拟：用 CDP 屏蔽外部请求，验证首屏是否仍能正常渲染。
 * 用法：node _jst/netblock.js <file> [blockPatterns...]
 */
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE = process.argv[2];
const PATTERNS = process.argv.slice(3);
const PORT = 9700 + Math.floor(Math.random() * 150);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'edgeblk-'));
const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-extensions', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
  '--window-size=1440,900', 'about:blank'], { stdio: 'ignore' });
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
    const on = raw => { const x = JSON.parse(raw); if (x.id === id) { ws.off('message', on); res(x); } };
    ws.on('message', on);
    ws.send(JSON.stringify({ id, method: m, params: p || {} }));
    setTimeout(() => rej(new Error('timeout ' + m)), 40000);
  });
}

(async () => {
  const ws = new WebSocket(await target());
  await new Promise(r => ws.on('open', r));
  let id = 0;
  const call = async (m, p) => {
    const r = await rpc(ws, ++id, m, p);
    if (r.error) throw new Error(m + ': ' + r.error.message);
    return r.result;
  };
  await call('Page.enable');
  await call('Network.enable');

  const blocked = [];
  ws.on('message', raw => {
    const m = JSON.parse(raw);
    if (m.method === 'Network.loadingFailed' || m.method === 'Network.responseReceived') {
      const u = m.params?.response?.url || '';
      if (m.params?.blockedReason) blocked.push(u.slice(0, 80));
    }
  });
  if (PATTERNS.length) await call('Network.setBlockedURLs', { urls: PATTERNS });

  const t0 = Date.now();
  await call('Page.navigate', { url: 'file:///' + FILE.replace(/\\/g, '/') });

  let firstCard = null, fullCard = null, ok = null;
  for (let i = 0; i < 400; i++) {
    const r = await call('Runtime.evaluate', {
      expression: `(()=>{const g=document.getElementById('phoneGrid');
        return JSON.stringify({n:document.querySelectorAll('.phone-card').length,
          painting:g?g.dataset.painting:'na',total:(window.PHONE_DATA||[]).length,
          font:getComputedStyle(document.body).fontFamily.slice(0,60),
          err:window.__errCount||0});})()`,
      returnByValue: true,
    });
    const v = JSON.parse(r.result.value || '{}');
    if (v.n > 0 && firstCard === null) firstCard = Date.now() - t0;
    if (v.total && v.n >= v.total && v.painting === '0') { fullCard = Date.now() - t0; ok = v; break; }
    await sleep(15);
  }
  console.log(JSON.stringify({
    blocked: PATTERNS, firstCardMs: firstCard, fullCardMs: fullCard,
    cards: ok && ok.n, total: ok && ok.total,
    effectiveFont: ok && ok.font,
  }, null, 1));
  ws.close(); child.kill();
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})().catch(e => { console.log('ERR', e.message); try { child.kill(); } catch (_) {} process.exit(1); });
