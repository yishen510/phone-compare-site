/**
 * 真浏览器键盘流程：弹层的焦点陷阱、焦点可见性、Esc 关闭与焦点归还。
 *
 * 为什么不能用 jsdom：jsdom 没有真实的 Tab 键导航与布局，
 * 无法判断"焦点是不是跑到背景页上"或"聚焦到的元素是不是 display:none"。
 *
 * 用法：node _jst/check_keyboard.js [url]
 * 默认测线上地址；本地调试传 http://127.0.0.1:PORT/index.html
 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL_ = process.argv[2] || 'https://yishen510.github.io/phone-compare-site/';
const PORT = 9950 + Math.floor(Math.random() * 40);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'kbd-'));
const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-sync', '--disable-extensions', `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${prof}`, '--window-size=1280,900', 'about:blank'], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const get = u => new Promise((res, rej) => {
  http.get(u, r => { let b = ''; r.on('data', d => b += d); r.on('end', () => { try { res(JSON.parse(b)); } catch (e) { rej(e); } }); }).on('error', rej);
});

let pass = 0, fail = 0;
const ok = (cond, name, detail) => {
  if (cond) { pass++; console.log('  PASS ' + name + (detail ? '  → ' + detail : '')); }
  else { fail++; console.log('  FAIL ' + name + (detail ? '  → ' + detail : '')); }
};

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
  const call = (method, params) => new Promise(res => {
    const id = ++seq;
    const on = raw => { const x = JSON.parse(raw); if (x.id === id) { ws.off('message', on); res(x.result); } };
    ws.on('message', on);
    ws.send(JSON.stringify({ id, method, params: params || {} }));
  });
  const evalJs = async expr => {
    const r = await call('Runtime.evaluate', { expression: `(()=>{${expr}})()`, returnByValue: true, awaitPromise: true });
    return r.result && r.result.value;
  };
  const key = async (k, code, vk, shift) => {
    const mods = shift ? 8 : 0;
    await call('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, modifiers: mods });
    await call('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, modifiers: mods });
    await sleep(60);
  };
  const TAB = () => key('Tab', 'Tab', 9, false);
  const SHIFT_TAB = () => key('Tab', 'Tab', 9, true);
  const ESC = () => key('Escape', 'Escape', 27, false);

  await call('Runtime.enable');
  await call('Page.enable');
  await call('Page.navigate', { url: URL_ });

  /* 等首屏 */
  for (let i = 0; i < 25; i++) {
    await sleep(600);
    const n = await evalJs(`return document.querySelectorAll('#phoneGrid .phone-card').length`);
    if (n > 0) break;
  }

  /* —— 用例 1：详情弹层的焦点陷阱 —— */
  console.log('\n① 详情弹层');
  /* 点击后是异步拉详情再渲染，断言必须等渲染完，不能在 click 同一帧里读 */
  await evalJs(`
    const b=document.querySelector('#phoneGrid [data-detail]');
    window.__trigger=b; b.focus(); b.click();
    return 1;
  `);
  await sleep(900);
  ok(await evalJs(`return document.getElementById('detailModal').hidden===false`), '详情弹层已打开');

  ok(await evalJs(`return !!document.activeElement.closest('#detailModal')`),
    '打开后焦点进入弹层', await evalJs(`return document.activeElement.tagName+'/'+(document.activeElement.textContent||'').trim().slice(0,12)`));

  /* 连按 Tab：焦点必须一直在弹层内，且聚焦元素真实可见 */
  const probe = `
    const a=document.activeElement;
    const m=document.getElementById('detailModal');
    const inModal=!!(a&&a.closest&&a.closest('#detailModal'));
    const visible=!!(a&&(a.getClientRects().length>0));
    const cs=getComputedStyle(a);
    return {inModal,visible,tag:a.tagName,label:(a.textContent||a.getAttribute('aria-label')||'').trim().slice(0,14),outline:parseFloat(cs.outlineWidth)||0};
  `;
  let escaped = 0, invisible = 0, noRing = 0;
  for (let i = 0; i < 22; i++) {
    await TAB();
    const s = await evalJs(probe);
    if (!s.inModal) escaped++;
    if (!s.visible) invisible++;
    if (s.outline < 1) noRing++;
  }
  ok(escaped === 0, 'Tab 连续 22 次不逃出弹层', escaped ? `${escaped} 次逃逸` : '');
  ok(invisible === 0, '聚焦元素均可见（未落到 display:none）', invisible ? `${invisible} 次不可见` : '');
  ok(noRing === 0, '每个聚焦位置都有可见焦点环', noRing ? `${noRing} 次无焦点环` : '');

  let backEscaped = 0;
  for (let i = 0; i < 6; i++) {
    await SHIFT_TAB();
    const s = await evalJs(probe);
    if (!s.inModal) backEscaped++;
  }
  ok(backEscaped === 0, 'Shift+Tab 反向循环同样不逃出', backEscaped ? `${backEscaped} 次逃逸` : '');

  /* Esc 关闭 + 焦点归还 */
  await ESC();
  await sleep(400);
  const closed = await evalJs(`return document.getElementById('detailModal').hidden===true`);
  ok(closed, 'Esc 关闭详情');
  ok(await evalJs(`return document.activeElement===window.__trigger`),
    '焦点归还给触发按钮', await evalJs(`return document.activeElement.tagName+'/'+(document.activeElement.textContent||'').trim().slice(0,10)`));

  /* —— 用例 2：数据说明弹层同样受管 —— */
  console.log('\n② 数据说明弹层');
  await evalJs(`document.getElementById('dataNotesBtn').click();return 1`);
  await sleep(500);
  ok(await evalJs(`return document.getElementById('notesModal').hidden===false`), '数据说明已打开');
  ok(await evalJs(`return !!document.activeElement.closest('#notesModal')`), '焦点进入说明弹层');
  let esc2 = 0;
  for (let i = 0; i < 14; i++) {
    await TAB();
    if (!(await evalJs(`return !!document.activeElement.closest('#notesModal')`))) esc2++;
  }
  ok(esc2 === 0, 'Tab 连续 14 次不逃出说明弹层', esc2 ? `${esc2} 次逃逸` : '');
  await ESC();
  await sleep(300);
  ok(await evalJs(`return document.getElementById('notesModal').hidden===true`), 'Esc 关闭说明弹层');

  /* —— 用例 3：对比弹层（第三层，同样受管） —— */
  console.log('\n③ 对比弹层');
  /* 一次点击后网格会重绘，旧节点被摘掉；第二次必须重新查询，
     否则点的是游离节点，事件根本不会冒泡到 document。 */
  await evalJs(`
    const b=document.querySelectorAll('#phoneGrid [data-compare]')[0];
    window.__cmpId=b.dataset.compare; b.focus(); b.click(); return 1;
  `);
  await sleep(700);
  /* 加入对比会重绘网格，旧按钮被销毁；不恢复的话焦点掉回 body，键盘用户每次操作都丢位置 */
  ok(await evalJs(`const a=document.activeElement;return a.dataset&&a.dataset.compare===window.__cmpId&&a.getClientRects().length>0`),
    '加入对比后焦点仍在该卡片的对比按钮', await evalJs(`const a=document.activeElement;return a.tagName+'/'+(a.dataset?a.dataset.compare:'')`));
  await evalJs(`document.querySelectorAll('#phoneGrid [data-compare]')[1].click();return 1`);
  await sleep(500);
  ok(await evalJs(`return Number((document.getElementById('dockCount')||{}).textContent)>=2`),
    '已选入 2 款参与对比', await evalJs(`return (document.getElementById('dockCount')||{}).textContent`));
  await evalJs(`document.getElementById('openCompare').click();return 1`);
  await sleep(800);
  ok(await evalJs(`return document.getElementById('compareModal').hidden===false`), '对比弹层已打开');
  ok(await evalJs(`return !!document.activeElement.closest('#compareModal')`), '焦点进入对比弹层');
  let esc3 = 0, invis3 = 0;
  for (let i = 0; i < 16; i++) {
    await TAB();
    const s3 = await evalJs(`const a=document.activeElement;return {in:!!a.closest('#compareModal'),vis:a.getClientRects().length>0}`);
    if (!s3.in) esc3++;
    if (!s3.vis) invis3++;
  }
  ok(esc3 === 0, 'Tab 连续 16 次不逃出对比弹层', esc3 ? `${esc3} 次逃逸` : '');
  ok(invis3 === 0, '对比弹层内聚焦元素均可见', invis3 ? `${invis3} 次不可见` : '');
  await ESC();
  await sleep(300);
  ok(await evalJs(`return document.getElementById('compareModal').hidden===true`), 'Esc 关闭对比弹层');

  /* —— 用例 4：单键快捷键不在输入框里误触发 —— */
  console.log('\n④ 快捷键边界');
  await evalJs(`const i=document.getElementById('searchInput');i.focus();i.value='';return 1`);
  const before = await evalJs(`return document.getElementById('phoneGrid').className`);
  await key('t', 'KeyT', 84, false);
  await sleep(200);
  const after = await evalJs(`return document.getElementById('phoneGrid').className`);
  ok(before === after, '在搜索框内按 t 不切视图', `${before} → ${after}`);

  await evalJs(`document.getElementById('searchInput').blur();return 1`);
  await key('t', 'KeyT', 84, false);
  await sleep(400);
  ok(await evalJs(`return document.getElementById('phoneGrid').dataset.forceView==='table'||!!document.querySelector('#phoneGrid table.phone-table')`),
    '不在输入框时按 t 可切到表格');

  ok(errors.length === 0, '全程无脚本报错', errors.slice(0, 2).join(' | '));

  console.log(`\n${pass} 通过 / ${fail} 失败`);
  ws.close(); child.kill();
  process.exit(fail ? 1 : 0);
})().catch(e => { console.log('探针异常', e && e.message); child.kill(); process.exit(1); });
