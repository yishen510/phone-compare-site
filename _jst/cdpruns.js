/**
 * 多轮采样：同一浏览器实例连续 navigate N 次，取中位数，避免单次噪声。
 * 用法：node _jst/cdpruns.js <file1> [file2 ...]
 */
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILES = process.argv.slice(2);
const RUNS = 5;
const PORT = 9500 + Math.floor(Math.random() * 300);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'edgeperf-'));
const child = spawn(EDGE, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-extensions', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
  '--window-size=1440,900', 'about:blank',
], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const median = a => { const b = a.slice().sort((x, y) => x - y); return b[Math.floor(b.length / 2)]; };

async function target() {
  for (let i = 0; i < 60; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const p = list.find(t => t.type === 'page');
      if (p && p.webSocketDebuggerUrl) return p.webSocketDebuggerUrl;
    } catch (e) {}
    await sleep(200);
  }
  throw new Error('CDP 未就绪');
}

function rpc(ws, id, method, params) {
  return new Promise((resolve, reject) => {
    const on = raw => { const m = JSON.parse(raw); if (m.id === id) { ws.off('message', on); resolve(m.result); } };
    ws.on('message', on);
    ws.send(JSON.stringify({ id, method, params: params || {} }));
    setTimeout(() => reject(new Error('timeout ' + method)), 40000);
  });
}

(async () => {
  const ws = new WebSocket(await target());
  await new Promise(r => ws.on('open', r));
  let id = 0;
  const call = (m, p) => rpc(ws, ++id, m, p);
  await call('Page.enable');
  await call('Performance.enable');

  const results = {};
  for (const file of FILES) {
    const url = 'file:///' + file.replace(/\\/g, '/');
    const runs = [];
    for (let r = 0; r < RUNS; r++) {
      // 清空缓存外的状态：用 about:blank 打断，再导航
      await call('Page.navigate', { url: 'about:blank' });
      await sleep(120);
      const before = Object.fromEntries((await call('Performance.getMetrics')).metrics.map(m => [m.name, m.value]));
      const t0 = Date.now();
      await call('Page.navigate', { url });

      let firstCard = null, fullCard = null;
      for (let i = 0; i < 300; i++) {
        const r = await call('Runtime.evaluate', {
          expression: `(()=>{const g=document.getElementById('phoneGrid');
            return JSON.stringify({n:document.querySelectorAll('.phone-card').length,
              painting:g?g.dataset.painting:'na',
              total:(window.PHONE_DATA||[]).length});})()`,
          returnByValue: true,
        });
        const v = JSON.parse(r.result.value || '{}');
        if (v.n > 0 && firstCard === null) firstCard = Date.now() - t0;
        if (v.total && v.n >= v.total && v.painting === '0') { fullCard = Date.now() - t0; break; }
        await sleep(10);
      }
      const after = Object.fromEntries((await call('Performance.getMetrics')).metrics.map(m => [m.name, m.value]));
      const nav = await call('Runtime.evaluate', {
        expression: `(()=>{const n=performance.getEntriesByType('navigation')[0]||{};
          return JSON.stringify({dcl:Math.round(n.domContentLoadedEventEnd||0),load:Math.round(n.loadEventEnd||0)});})()`,
        returnByValue: true,
      });
      const nv = JSON.parse(nav.result.value || '{}');
      runs.push({
        firstCard, fullCard,
        dcl: nv.dcl, load: nv.load,
        scriptMs: Math.round((after.ScriptDuration - before.ScriptDuration) * 1000),
        layoutMs: Math.round((after.LayoutDuration - before.LayoutDuration) * 1000),
        styleMs: Math.round((after.RecalcStyleDuration - before.RecalcStyleDuration) * 1000),
        taskMs: Math.round((after.TaskDuration - before.TaskDuration) * 1000),
        layoutCount: Math.round(after.LayoutCount - before.LayoutCount),
        nodes: Math.round(after.Nodes),
      });
      await sleep(80);
    }
    const agg = {};
    for (const k of ['firstCard', 'fullCard', 'dcl', 'load', 'scriptMs', 'layoutMs', 'styleMs', 'taskMs', 'layoutCount', 'nodes']) {
      agg[k] = median(runs.filter(x => x[k] != null).map(x => x[k]));
    }
    results[path.basename(file)] = { median: agg, runs: runs.map(r => [r.firstCard, r.fullCard, r.layoutMs, r.taskMs]) };
  }
  console.log(JSON.stringify(results, null, 1));
  ws.close(); child.kill();
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})().catch(e => { console.log('ERR', e.message); try { child.kill(); } catch (_) {} process.exit(1); });
