/**
 * 截图核对分页条视觉：node _jst/shot_pager.js [输出文件名] [--desktop]
 * 滚到分页条位置截当前视口（移动端 390×844 或桌面 1440×900）。
 */
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const OUT = path.resolve(process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2] : '_jst/pager.png');
const DESKTOP = process.argv.includes('--desktop');
const FILE = path.resolve(process.argv.slice(2).find(a => !a.startsWith('--') && /\.html$/.test(a)) || 'index.html');
const PORT = 9700 + Math.floor(Math.random() * 200);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'edgeshot-'));
const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-extensions', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
  '--window-size=1440,900', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let seq = 0;
const rpc = (ws, id, m, p) => new Promise((res, rej) => {
  const on = raw => { const x = JSON.parse(raw); if (x.id === id) { ws.off('message', on); res(x.result); } };
  ws.on('message', on);
  ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  setTimeout(() => rej(new Error('timeout ' + m)), 60000);
});

(async () => {
  let url = null;
  for (let i = 0; i < 80 && !url; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const p = list.find(t => t.type === 'page');
      if (p) url = p.webSocketDebuggerUrl;
    } catch (e) {}
    if (!url) await sleep(250);
  }
  const ws = new WebSocket(url);
  await new Promise(r => ws.on('open', r));
  const call = (m, p) => rpc(ws, ++seq, m, p);
  await call('Page.enable'); await call('Runtime.enable');
  if (!DESKTOP) await call('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
  const ev = async e => { const r = await call('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true }); return r && r.result ? r.result.value : null; };
  await call('Page.navigate', { url: 'file:///' + FILE.replace(/\\/g, '/') });
  await ev(`new Promise(r=>{const t=setInterval(()=>{const g=document.getElementById('phoneGrid');
    if(g&&g.querySelector('.phone-card')&&g.dataset.painting==='0'){clearInterval(t);r(1);}},30)})`);
  await sleep(1600);
  /* 屏外卡片受 content-visibility:auto 跳过渲染（既有特性），
     所以必须真的滚到分页条附近再截视口，否则拍到的是空壳卡片。 */
  const scrolled = await ev(`(()=>{const b=document.getElementById('pagerBar');if(!b)return '0';
    const y=b.getBoundingClientRect().top+(window.scrollY||0)-window.innerHeight+240;
    const se=document.scrollingElement||document.documentElement;
    se.scrollTop=y; window.scrollTo(0,y);
    return String(Math.round(window.scrollY||se.scrollTop));})()`);
  await sleep(900);
  const box = JSON.parse(await ev(`(()=>JSON.stringify({y:Math.round(window.scrollY||0),h:window.innerHeight}))()`));
  console.log('滚动到 y =', scrolled, '实际', box.y, '视口高', box.h);
  const shot = await call('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
  console.log('已保存', OUT, `${(fs.statSync(OUT).size / 1024).toFixed(0)} KB`);
  ws.close(); child.kill(); process.exit(0);
})();
