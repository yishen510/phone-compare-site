/* 一次开一个浏览器，连续渲染多个页面并各自落盘。
   用法：node _jst/dump_many.js <jobs.json> <outDir> [waitMs]
   jobs.json: [{"key":"vivo-y600","url":"https://..."}, ...]
   为什么要它：单页 dump_rendered.js 每次都要起一次 Edge（约 2.2s 冷启）+ 导航等待，
   批量补数据时 30 台就要 6 分钟纯冷启。复用一个实例能把时间压到 1/3。 */
const { spawn } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path'), http = require('http');
const WebSocket = require('ws');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const [JOBS, OUTDIR, WAIT] = process.argv.slice(2);
const waitMs = Number(WAIT || 7000);
const jobs = JSON.parse(fs.readFileSync(JOBS, 'utf8'));
if (!fs.existsSync(OUTDIR)) fs.mkdirSync(OUTDIR, { recursive: true });
const PORT = 9100 + Math.floor(Math.random() * 60);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'dumpmany-'));
const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-sync', '--disable-extensions', `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const get = u => new Promise((res, rej) => { http.get(u, r => { let b = ''; r.on('data', d => b += d); r.on('end', () => { try { res(JSON.parse(b)) } catch (e) { rej(e) } }) }).on('error', rej); });
(async () => {
  await sleep(2200);
  const list = await get(`http://127.0.0.1:${PORT}/json/list`);
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise(r => ws.on('open', r));
  let seq = 0;
  const call = (m, p) => new Promise(res => { const id = ++seq; const on = raw => { const x = JSON.parse(raw); if (x.id === id) { ws.off('message', on); res(x.result); } }; ws.on('message', on); ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await call('Page.enable'); await call('Runtime.enable');
  await call('Emulation.setDeviceMetricsOverride', { width: 1366, height: 900, deviceScaleFactor: 1, mobile: false });
  for (const [i, j] of jobs.entries()) {
    await call('Page.navigate', { url: j.url });
    await sleep(waitMs);
    await call('Runtime.evaluate', { expression: 'window.scrollTo(0, document.body.scrollHeight)' });
    await sleep(1200);
    await call('Runtime.evaluate', { expression: 'window.scrollTo(0, 0)' });
    await sleep(400);
    const r = await call('Runtime.evaluate', { expression: `document.body.innerText||''`, returnByValue: true });
    const text = (r.result && r.result.value) || '';
    fs.writeFileSync(path.join(OUTDIR, j.key + '.txt'), text, 'utf8');
    console.log(`[${i + 1}/${jobs.length}] ${j.key} ${text.length} chars`);
  }
  ws.close(); child.kill(); process.exit(0);
})().catch(e => { console.log('ERR', e && e.message); child.kill(); process.exit(1); });
