/**
 * 打印排版体检：模拟 print 媒体，检查两件事。
 *   ① 详情页打印：只留参数，去掉导航/复制/打印按钮，深色转浅色
 *   ② 列表页打印：不能是空白（原来无条件隐藏 body 下所有元素，Ctrl+P 出白纸）
 *
 * 用 Emulation.setEmulatedMedia({media:'print'}) 让浏览器真的套用 @media print，
 * 再读计算样式并生成 PDF 核对页数。
 *
 * 用法：node _jst/check_print.js [url]
 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL_ = process.argv[2] || 'https://yishen510.github.io/phone-compare-site/';
const PORT = 9680 + Math.floor(Math.random() * 40);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'pr-'));
const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-sync', '--disable-extensions', `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const get = u => new Promise((res, rej) => {
  http.get(u, r => { let b = ''; r.on('data', d => b += d); r.on('end', () => { try { res(JSON.parse(b)); } catch (e) { rej(e); } }); }).on('error', rej);
});
let pass = 0, fail = 0;
const ok = (c, n, d) => { if (c) { pass++; console.log('  PASS ' + n + (d ? '  → ' + d : '')); } else { fail++; console.log('  FAIL ' + n + (d ? '  → ' + d : '')); } };

(async () => {
  await sleep(2000);
  const list = await get(`http://127.0.0.1:${PORT}/json/list`);
  const page = list.find(t => t.type === 'page' && /about:blank/.test(t.url)) || list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise(r => ws.on('open', r));
  let seq = 0;
  const call = (m, p) => new Promise(res => {
    const id = ++seq;
    const on = raw => { const x = JSON.parse(raw); if (x.id === id) { ws.off('message', on); res(x.result); } };
    ws.on('message', on); ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  });
  const ev = async e => {
    const r = await call('Runtime.evaluate', { expression: `(()=>{${e}})()`, returnByValue: true });
    return r.result && r.result.value;
  };

  await call('Page.enable');
  await call('Runtime.enable');
  await call('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  await call('Page.navigate', { url: URL_ });
  for (let i = 0; i < 25; i++) {
    await sleep(500);
    if (await ev(`return document.querySelectorAll('#phoneGrid .phone-card').length`) > 0) break;
  }
  await sleep(600);

  const countPdfPages = b64 => {
    const buf = Buffer.from(b64, 'base64').toString('latin1');
    const m = buf.match(/\/Type\s*\/Page[^s]/g);
    return m ? m.length : 0;
  };

  /* —— ① 列表页打印 —— */
  console.log('\n① 列表页打印');
  await call('Emulation.setEmulatedMedia', { media: 'print' });
  await sleep(400);
  const listState = JSON.parse(await ev(`
    const vis = el => el && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0;
    const cards = [...document.querySelectorAll('#phoneGrid .phone-card')].filter(vis).length;
    const text = (document.body.innerText || '').trim().length;
    return JSON.stringify({
      bodyBg: getComputedStyle(document.body).backgroundColor,
      headerShown: vis(document.querySelector('header')),
      footerShown: vis(document.querySelector('footer')),
      heroShown: vis(document.querySelector('.hero')),
      filtersShown: vis(document.getElementById('filtersPanel')),
      cards,
      text
    });
  `));
  ok(!listState.headerShown, '顶栏不打印');
  ok(!listState.footerShown, '页脚不打印');
  ok(!listState.heroShown, '首屏大图不打印');
  ok(!listState.filtersShown, '侧栏筛选不打印');
  ok(listState.cards > 0, '卡片会打印', `${listState.cards} 张`);
  ok(listState.text > 800, '纸面有实质内容', `${listState.text} 字`);
  ok(/rgb\(255,\s*255,\s*255\)/.test(listState.bodyBg), '底色转白', listState.bodyBg);

  const pdf1 = await call('Page.printToPDF', { printBackground: true, paperWidth: 8.27, paperHeight: 11.69 });
  const pages1 = countPdfPages(pdf1.data);
  ok(pages1 >= 1, '导出 PDF 至少 1 页', `${pages1} 页 / ${Math.round(pdf1.data.length * 0.75 / 1024)}KB`);

  /* —— ② 详情页打印 —— */
  console.log('\n② 详情页打印');
  await call('Emulation.setEmulatedMedia', { media: 'screen' });
  await sleep(300);
  await ev(`document.querySelector('#phoneGrid [data-detail]').click(); return 1`);
  await sleep(1200);
  await call('Emulation.setEmulatedMedia', { media: 'print' });
  await sleep(500);
  const detState = JSON.parse(await ev(`
    const vis = el => el && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0;
    const m = document.getElementById('detailModal');
    const title = (m.querySelector('h2') || {}).textContent || '';
    const bg = getComputedStyle(m).backgroundColor;
    const chrome = ['.modal-close', '.detail-nav', '.detail-share'].filter(s => vis(m.querySelector(s)));
    const text = (m.innerText || '').trim().length;
    return JSON.stringify({ shown: vis(m), title: title.slice(0, 14), bg, chrome, text,
      specRows: m.querySelectorAll('.spec-row').length,
      declared: Number(((m.querySelector('.spec-head span')||{}).textContent||'').match(/(\\d+)/)?.[1] || 0) });
  `));
  ok(detState.shown, '详情内容会打印');
  ok(detState.chrome.length === 0, '交互按钮不打印', detState.chrome.join(',') || '已隐藏');
  ok(/rgb\(255,\s*255,\s*255\)/.test(detState.bg), '详情底色转白', detState.bg);
  /* 详情只渲染「已核验字段」，台数不固定（这台 9 行），
     用标题里的「N 项」交叉核对，比卡死一个阈值可靠 */
  ok(detState.specRows >= 5 && detState.specRows === detState.declared,
    '参数行数与声明的项数一致', `${detState.specRows} 行 / 声明 ${detState.declared} 项`);
  ok(detState.text > 400, '纸面文字量足够', `${detState.text} 字`);

  const pdf2 = await call('Page.printToPDF', { printBackground: true, paperWidth: 8.27, paperHeight: 11.69 });
  const pages2 = countPdfPages(pdf2.data);
  ok(pages2 >= 1, '详情 PDF 至少 1 页', `${pages2} 页`);

  /* 截图留档 */
  await call('Emulation.setEmulatedMedia', { media: 'print' });
  await sleep(300);
  const shot = await call('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true });
  const out = path.join(os.tmpdir(), 'print-detail.png');
  fs.writeFileSync(out, Buffer.from(shot.data, 'base64'));
  console.log('截图：' + out);

  console.log(`\n${pass} 通过 / ${fail} 失败`);
  ws.close(); child.kill();
  process.exit(fail ? 1 : 0);
})().catch(e => { console.log('探针异常', e && e.message); child.kill(); process.exit(1); });
