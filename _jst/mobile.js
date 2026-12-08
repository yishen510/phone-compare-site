/**
 * 移动端布局检查：按常见手机视口渲染，找横向溢出、被裁切的元素。
 * 用法：node _jst/mobile.js <file>
 */
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE = process.argv[2];
const PORT = 9600 + Math.floor(Math.random() * 150);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'edgemob-'));
const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-extensions', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });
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

const VIEWS = [
  { name: 'iPhone SE', w: 375, h: 667, dpr: 2 },
  { name: 'iPhone 15', w: 393, h: 852, dpr: 3 },
  { name: 'Pixel 7', w: 412, h: 915, dpr: 2.6 },
  { name: 'iPad mini', w: 768, h: 1024, dpr: 2 },
];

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
  await call('Runtime.enable');

  const out = [];
  for (const v of VIEWS) {
    await call('Emulation.setDeviceMetricsOverride', {
      width: v.w, height: v.h, deviceScaleFactor: v.dpr, mobile: true,
    });
    await call('Page.navigate', { url: 'file:///' + FILE.replace(/\\/g, '/') });
    // 等画完
    for (let i = 0; i < 300; i++) {
      const r = await call('Runtime.evaluate', {
        expression: `(()=>{const g=document.getElementById('phoneGrid');
          return g?(g.dataset.painting||'na'):'na'})()`, returnByValue: true,
      });
      if (r.result.value === '0') break;
      await sleep(20);
    }
    const r = await call('Runtime.evaluate', {
      expression: `(()=>{
        const de=document.documentElement, iw=window.innerWidth;
        const over=[];
        // 找出比视口宽、且确实溢出到屏幕外的元素
        document.querySelectorAll('body *').forEach(el=>{
          const b=el.getBoundingClientRect();
          if(b.width>0 && b.right>iw+2 && b.width<iw*3){
            const t=(el.className&&typeof el.className==='string')?el.className.split(' ')[0]:el.tagName;
            if(over.length<6) over.push({cls:String(t).slice(0,28),right:Math.round(b.right),w:Math.round(b.width)});
          }
        });
        const cards=[...document.querySelectorAll('.phone-card')];
        const grid=document.getElementById('phoneGrid');
        const cs=grid?getComputedStyle(grid):null;
        return JSON.stringify({
          vw:iw, scrollW:de.scrollWidth, hOverflow:de.scrollWidth>iw+2,
          cards:cards.length, cols:cs?cs.gridTemplateColumns.split(' ').length:0,
          firstCardW:cards[0]?Math.round(cards[0].getBoundingClientRect().width):0,
          overflowing:over,
          tapTargetsSmall:[...document.querySelectorAll('button,a')]
            .filter(e=>{const b=e.getBoundingClientRect();return b.width>0&&b.height>0&&(b.height<28||b.width<28);}).length,
        });
      })()`, returnByValue: true,
    });
    out.push({ view: `${v.name} ${v.w}x${v.h}`, ...JSON.parse(r.result.value || '{}') });
  }
  console.log(JSON.stringify(out, null, 1));
  ws.close(); child.kill();
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})().catch(e => { console.log('ERR', e.message); try { child.kill(); } catch (_) {} process.exit(1); });
