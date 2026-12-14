/* 反复滚动到底再落盘文本。
   为什么需要：荣耀商城分类页（/cn/shop/list-36）首屏只渲染约 9–20 张商品卡，
   一次 scrollTo(bottom) 不会触发后续加载；?page= 参数也无效。
   这个脚本按小步长反复滚动（默认 12 次，每次 700px + 等 900ms），把懒加载的卡片逼出来后落盘。

   用法：node _jst/dump_scrolled.js <url> <out.txt> [scrolls] [waitMs] */
const { spawn } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path'), http = require('http');
const WebSocket = require('ws');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const [URL_, OUT, SCROLLS, WAIT] = process.argv.slice(2);
const scrolls = Number(SCROLLS || 12);
const waitMs = Number(WAIT || 9000);
const PORT = 9300 + Math.floor(Math.random() * 60);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'dumpscroll-'));
const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-sync', '--disable-extensions', `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const get = u => new Promise((res, rej) => { http.get(u, r => { let b = ''; r.on('data', d => b += d); r.on('end', () => { try { res(JSON.parse(b)); } catch (e) { rej(e); } }) }).on('error', rej); });

(async () => {
  await sleep(2200);
  const list = await get(`http://127.0.0.1:${PORT}/json/list`);
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise(r => ws.on('open', r));
  let seq = 0;
  const call = (m, p) => new Promise(res => {
    const id = ++seq;
    const on = raw => { const x = JSON.parse(raw); if (x.id === id) { ws.off('message', on); res(x.result); } };
    ws.on('message', on);
    ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  });
  await call('Page.enable'); await call('Runtime.enable');
  await call('Emulation.setDeviceMetricsOverride', { width: 1366, height: 900, deviceScaleFactor: 1, mobile: false });
  await call('Page.navigate', { url: URL_ });
  await sleep(waitMs);

  const count = async () => {
    const r = await call('Runtime.evaluate', {
      expression: `(document.body.innerText.match(/预估到手价/g)||[]).length`, returnByValue: true });
    return (r.result && r.result.value) || 0;
  };
  console.log('初始卡片数', await count());

  for (let i = 0; i < scrolls; i++) {
    await call('Runtime.evaluate', {
      expression: `window.scrollBy(0, 700); (document.scrollingElement||document.body).scrollTop += 1;` });
    await sleep(900);
    if ((i + 1) % 3 === 0) console.log(`  滚动 ${i + 1}/${scrolls}，卡片数`, await count());
  }
  await sleep(1500);
  const r = await call('Runtime.evaluate', { expression: `document.body.innerText||''`, returnByValue: true });
  const text = (r.result && r.result.value) || '';
  fs.writeFileSync(OUT, text, 'utf8');
  console.log(`dumped ${text.length} chars → ${OUT}，卡片数`, (text.match(/预估到手价/g) || []).length);
  ws.close(); child.kill(); process.exit(0);
})().catch(e => { console.log('ERR', e && e.message); child.kill(); process.exit(1); });
