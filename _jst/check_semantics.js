/**
 * 语义体检：给屏幕阅读器用的结构是否成立。
 *
 * 查十项：lang / 地标 / 标题层级 / 图标按钮可访问名 / 表单标签 /
 *        图片替代文本 / 动态区域 aria-live / 弹层 dialog 语义 /
 *        表格表头 scope / 链接可辨别文本。
 *
 * 用真实浏览器算「可访问名」，比在源码里看 aria-label 更接近读屏结果。
 * 用法：node _jst/check_semantics.js [url]
 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL_ = process.argv[2] || 'https://yishen510.github.io/phone-compare-site/';
const PORT = 9620 + Math.floor(Math.random() * 40);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'sem-'));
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
  await call('Page.navigate', { url: URL_ });
  for (let i = 0; i < 25; i++) {
    await sleep(500);
    if (await ev(`return document.querySelectorAll('#phoneGrid .phone-card').length`) > 0) break;
  }
  await sleep(800);

  /* ① 语言与地标 */
  console.log('\n① 语言与地标');
  ok(await ev(`return document.documentElement.lang === 'zh-CN'`), 'html lang 为 zh-CN',
    await ev(`return document.documentElement.lang`));
  const lm = JSON.parse(await ev(`
    const n = s => document.querySelectorAll(s).length;
    return JSON.stringify({header:n('header'),nav:n('nav'),main:n('main'),footer:n('footer')});
  `));
  ok(lm.main === 1, 'main 唯一', `${lm.main} 个`);
  ok(lm.header >= 1 && lm.nav >= 1 && lm.footer >= 1, 'header/nav/footer 齐备',
    `header ${lm.header} / nav ${lm.nav} / footer ${lm.footer}`);

  /* ② 标题层级 */
  console.log('\n② 标题层级');
  const hs = JSON.parse(await ev(`
    const list = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')]
      .filter(h => h.getClientRects().length)
      .map(h => ({lv: Number(h.tagName[1]), t: (h.textContent||'').trim().slice(0,10)}));
    return JSON.stringify(list);
  `));
  const h1 = hs.filter(x => x.lv === 1);
  ok(h1.length === 1, 'h1 唯一', `${h1.length} 个${h1[0] ? '「' + h1[0].t + '」' : ''}`);
  let jumps = [];
  for (let i = 1; i < hs.length; i++) if (hs[i].lv - hs[i - 1].lv > 1) jumps.push(`${hs[i - 1].lv}→${hs[i].lv}`);
  ok(jumps.length === 0, '标题不跳级', jumps.join(',') || '连续');

  /* ③ 图标按钮的可访问名 */
  console.log('\n③ 按钮可访问名');
  const btnNoName = JSON.parse(await ev(`
    const bad = [];
    document.querySelectorAll('button').forEach(b => {
      if (!b.getClientRects().length) return;
      const name = (b.getAttribute('aria-label') || b.getAttribute('title') ||
                    b.textContent || '').replace(/\\s+/g,'').trim();
      /* 纯符号名（♡ ♥ ✓ × ↗ 等）读屏念不出含义，等同于没有名字 */
      if (!name || /^[\\u2190-\\u2BFF\\u2600-\\u27BF\\u25A0-\\u25FF×✓]+$/.test(name)) {
        bad.push((b.className || b.id || 'button').toString().split(' ')[0] + ':' + (name || '(空)'));
      }
    });
    return JSON.stringify(bad.slice(0, 6));
  `));
  ok(btnNoName.length === 0, '图标按钮都有文字名或 aria-label', btnNoName.join(' '));

  /* ④ 表单控件标签 */
  const noLabel = JSON.parse(await ev(`
    const bad = [];
    document.querySelectorAll('input,select,textarea').forEach(el => {
      if (el.type === 'hidden' || !el.getClientRects().length) return;
      const byFor = el.id && document.querySelector('label[for="' + el.id + '"]');
      const wrapped = el.closest('label');
      const aria = el.getAttribute('aria-label');
      if (!byFor && !wrapped && !aria) bad.push((el.id || el.tagName) + ':' + el.type);
    });
    return JSON.stringify(bad.slice(0, 6));
  `));
  ok(noLabel.length === 0, '输入控件都有标签', noLabel.join(' '));

  /* ⑤ 图片替代文本 */
  const imgNoAlt = JSON.parse(await ev(`
    const bad = [];
    document.querySelectorAll('img').forEach(im => {
      if (!im.getAttribute('alt') && im.getAttribute('aria-hidden') !== 'true') bad.push(im.src.slice(-24));
    });
    return JSON.stringify(bad.slice(0, 4));
  `));
  ok(imgNoAlt.length === 0, '图片都有 alt', imgNoAlt.join(' '));

  /* ⑥ 动态区域 */
  console.log('\n④ 动态区域与弹层');
  const live = JSON.parse(await ev(`
    const has = el => el && (el.getAttribute('aria-live') || el.getAttribute('role') === 'status' || el.getAttribute('role') === 'alert');
    return JSON.stringify({ toasts: has(document.getElementById('toast')),
      count: has(document.getElementById('resultCount')), empty: has(document.getElementById('emptyState')) });
  `));
  ok(live.toasts, '提示条是 live region', JSON.stringify(live));

  /* ⑦ 弹层语义：开一个详情看 role/aria-modal */
  await ev(`document.querySelector('#phoneGrid [data-detail]').click(); return 1`);
  await sleep(1200);
  const dlg = JSON.parse(await ev(`
    const m = document.getElementById('detailModal');
    return JSON.stringify({
      role: m.getAttribute('role'),
      modal: m.getAttribute('aria-modal'),
      labelled: !!(m.getAttribute('aria-labelledby') && document.getElementById(m.getAttribute('aria-labelledby'))),
      labelledByText: (() => { const id = m.getAttribute('aria-labelledby'); const el = id && document.getElementById(id); return el ? el.textContent.trim().slice(0,10) : ''; })()
    });
  `));
  ok(dlg.role === 'dialog', '详情弹层 role=dialog', String(dlg.role));
  ok(dlg.modal === 'true', '详情弹层 aria-modal=true', String(dlg.modal));
  ok(dlg.labelled, '弹层有 aria-labelledby 指向标题', dlg.labelledByText);

  /* ⑧ 表格表头：先切到表格视图，否则页面上根本没有 table，断言会空过 */
  await ev(`document.getElementById('detailModal').hidden || document.querySelector('#detailModal [data-close]').click(); return 1`);
  await sleep(300);
  await ev(`document.querySelector('[data-view="table"]').click(); return 1`);
  await sleep(900);
  const thScope = JSON.parse(await ev(`
    const bad = [];
    document.querySelectorAll('table').forEach(t => {
      t.querySelectorAll('th').forEach(th => { if (!th.getAttribute('scope')) bad.push(th.textContent.trim().slice(0,6)); });
    });
    return JSON.stringify(bad.slice(0, 5));
  `));
  const tableN = await ev(`return document.querySelectorAll('#phoneGrid table').length`);
  ok(tableN > 0, '已切到表格视图', `${tableN} 张表`);
  ok(thScope.length === 0, '表头都带 scope', thScope.join(' ') || '全部带 scope');

  /* ⑨ 链接文本可辨别 */
  const vague = JSON.parse(await ev(`
    const bad = [];
    document.querySelectorAll('a[href]').forEach(a => {
      if (!a.getClientRects().length) return;
      const t = (a.textContent || '').replace(/\\s+/g,'').trim();
      if (!t || /^(点击这里|这里|更多|详情|了解更多)$/.test(t)) bad.push(t || '(空)');
    });
    return JSON.stringify([...new Set(bad)].slice(0, 5));
  `));
  ok(vague.length === 0, '没有含糊的链接文字', vague.join(' '));

  console.log(`\n${pass} 通过 / ${fail} 失败`);
  ws.close(); child.kill();
  process.exit(fail ? 1 : 0);
})().catch(e => { console.log('探针异常', e && e.message); child.kill(); process.exit(1); });
