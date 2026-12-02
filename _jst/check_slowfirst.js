/**
 * 慢网首开体检：把网络限到「慢速 3G」，清掉缓存，看用户多久能看到东西。
 *
 * 为什么单独测：首屏 HTML 里塞了 0.63MB 内联数据，
 * 光纤下无所谓，弱网下这几百 KB 决定了用户会不会直接关掉。
 *
 * 断言：
 *   ① 首屏有可见内容（FCP）不超过 8s
 *   ② 数据到达前页面不是白屏（有骨架/占位或已有静态内容）
 *   ③ 加载期间不出现脚本错误
 *
 * 用法：node _jst/check_slowfirst.js [url] [kbps]
 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL_ = process.argv[2] || 'https://yishen510.github.io/phone-compare-site/';
const KBPS = Number(process.argv[3] || 400);          // 慢速 3G ≈ 400kbps
const PORT = 9650 + Math.floor(Math.random() * 40);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'slow-'));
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
  const errors = [];
  ws.on('message', raw => {
    const m = JSON.parse(raw);
    if (m.method === 'Runtime.exceptionThrown') {
      const d = m.params.exceptionDetails;
      errors.push((d.exception && d.exception.description || d.text || '').split('\n')[0]);
    }
  });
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
  await call('Network.enable');
  await call('Network.setCacheDisabled', { cacheDisabled: true });
  await call('Network.emulateNetworkConditions', {
    offline: false,
    latency: 300,                                     // 300ms RTT
    downloadThroughput: KBPS * 1024 / 8,              // kbps → B/s
    uploadThroughput: 50 * 1024 / 8,
  });

  console.log(`\n限速 ${KBPS}kbps / RTT 300ms，缓存关闭`);
  const t0 = Date.now();
  await call('Page.navigate', { url: URL_ });

  /* 采样：每 1.5s 记录一次页面状态，直到卡片出现或超时 40s */
  const marks = [];
  let cards = 0, fcp = null, sawSkeleton = false;
  for (let i = 0; i < 27; i++) {
    await sleep(1500);
    /* 导航过程中执行上下文会被销毁，这一拍 evaluate 拿不到值。
       以前直接 JSON.parse(undefined) 会把整条测试判成"探针异常"，
       这里如实记成"未就绪"继续采样，别把加载慢当成脚本崩溃。 */
    const raw = await ev(`
      const n = document.querySelectorAll('#phoneGrid .phone-card').length;
      const sk = document.querySelectorAll('.sk-line,.skeleton,.phone-card.is-skeleton').length;
      const txt = (document.body.innerText || '').trim().length;
      return JSON.stringify({n, sk, txt});
    `);
    if (!raw) { marks.push(`${Math.round((Date.now() - t0) / 1000)}s: 未就绪`); continue; }
    const s = JSON.parse(raw);
    cards = s.n;
    if (s.sk > 0) sawSkeleton = true;
    if (fcp === null && s.txt > 40) fcp = Date.now() - t0;
    marks.push(`${Math.round((Date.now() - t0) / 1000)}s: 卡${s.n} 骨架${s.sk} 字${s.txt}`);
    if (cards > 0) break;
  }
  const total = Date.now() - t0;
  console.log('  采样：' + marks.join(' | '));

  ok(fcp !== null && fcp <= 8000, '首屏可见内容 ≤ 8s', fcp === null ? '始终白屏' : `${(fcp / 1000).toFixed(1)}s`);
  ok(sawSkeleton, '加载期间有骨架/占位', sawSkeleton ? '出现' : '未出现');
  ok(cards > 0, '慢网下最终仍能渲染卡片', `${cards} 张 / ${(total / 1000).toFixed(1)}s`);
  ok(errors.length === 0, '加载期间无脚本错误', errors.slice(0, 2).join(' | '));

  console.log(`\n${pass} 通过 / ${fail} 失败`);
  ws.close(); child.kill();
  process.exit(fail ? 1 : 0);
})().catch(e => { console.log('探针异常', e && e.message); child.kill(); process.exit(1); });
