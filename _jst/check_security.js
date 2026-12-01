/**
 * 安全性回归：注入面、外链协议、存储投毒、写入失败。
 *
 * 这个站没有后端，攻击面集中在三处：
 *   ① 地址栏参数（?q / ?brand / ?model）被回显到页面
 *   ② localStorage 里的内容（收藏、搜索历史、权重、预设）被渲染
 *   ③ 数据里的外链字段被写成 <a href>
 * 前两处靠 esc()，第三处靠 safeUrl() 的协议白名单——esc 只转字符，
 * 挡不住 javascript: 这种合法字符串。
 *
 * 用法：node _jst/check_security.js [index.html]
 */
const fs = require('fs');
const { JSDOM } = require('jsdom');
let shim = () => {};
try { shim = require('./fetch_shim'); } catch (e) {}

const FILE = process.argv[2] || 'index.html';
const HTML = fs.readFileSync(FILE, 'utf8');
const sleep = ms => new Promise(r => setTimeout(r, ms));
let pass = 0, fail = 0;
const ok = (c, n, d) => { if (c) { pass++; console.log('  PASS ' + n + (d ? '  → ' + d : '')); } else { fail++; console.log('  FAIL ' + n + (d ? '  → ' + d : '')); } };

const PAYLOAD = '<img src=x onerror="window.__pwned=1">';

function boot(url, store, tweak) {
  const env = { errs: [] };
  env.dom = new JSDOM(HTML, {
    runScripts: 'dangerously', url, pretendToBeVisual: true,
    beforeParse(w) {
      w.matchMedia = q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} });
      w.requestIdleCallback = cb => setTimeout(() => cb({ timeRemaining: () => 8 }), 0);
      w.scrollTo = () => {};
      w.HTMLElement.prototype.scrollIntoView = function () {};
      w.addEventListener('error', e => env.errs.push(String(e.message).slice(0, 80)));
      if (store) for (const k in store) { try { w.localStorage.setItem(k, store[k]); } catch (e) {} }
      if (tweak) tweak(w);
      shim(w);
    },
  });
  return env;
}

function scan(d) {
  return {
    imgs: d.querySelectorAll('img[src="x"]').length,
    handlers: d.querySelectorAll('[onerror],[onclick],[onload]').length,
  };
}

(async () => {
  /* ① 地址栏参数 */
  console.log('\n① 地址栏参数注入');
  for (const [label, url] of [
    ['?q=', 'https://x.test/?q=' + encodeURIComponent(PAYLOAD)],
    ['?brand=', 'https://x.test/?brand=' + encodeURIComponent(PAYLOAD)],
    ['?model=', 'https://x.test/?model=' + encodeURIComponent(PAYLOAD)],
  ]) {
    const { dom } = boot(url);
    await sleep(2900);
    const s = scan(dom.window.document);
    ok(s.imgs === 0 && s.handlers === 0 && !dom.window.__pwned, `${label} 未产生可执行节点`, `img ${s.imgs} / 事件属性 ${s.handlers}`);
    dom.window.close();
  }

  /* ② 本地存储投毒 */
  console.log('\n② 本地存储注入');
  for (const [label, key] of [
    ['搜索历史', 'phoneindex.searches.v1'],
    ['最近浏览', 'phoneindex.recent.v1'],
    ['收藏', 'phoneindex.favs.v1'],
    ['需求预设', 'phoneindex.presets.v1'],
  ]) {
    const val = key.endsWith('presets.v1')
      ? JSON.stringify([{ name: PAYLOAD, priorities: ['续航'] }])
      : JSON.stringify([PAYLOAD]);
    const { dom } = boot('https://x.test/', { [key]: val });
    await sleep(2900);
    const s = scan(dom.window.document);
    ok(s.imgs === 0 && s.handlers === 0 && !dom.window.__pwned, `${label} 注入未生效`, `img ${s.imgs}`);
    dom.window.close();
  }

  /* ③ 外链协议白名单 */
  console.log('\n③ 外链协议');
  {
    const { dom } = boot('https://x.test/', null, w => {
      /* 运行时把来源改伪协议，验证渲染时被降级 —— 数据录错也不该变成可执行链接 */
      queueMicrotask(() => {
        const list = w.PHONE_DATA || [];
        const p = list.find(x => x.id === 'osta-o1-pro') || list[0];
        if (p) { p.source = 'javascript:window.__pwned=1'; p.priceSource = 'javascript:window.__pwned=1'; }
      });
    });
    await sleep(3000);
    const d = dom.window.document;
    const p = dom.window.PHONE_DATA.find(x => x.id === 'osta-o1-pro');
    d.querySelector('[data-detail="osta-o1-pro"]')?.click();
    await sleep(1200);
    const hrefs = [...d.querySelectorAll('#detailModal a[href]')].map(a => a.getAttribute('href'));
    ok(hrefs.length > 0, '详情里有来源链接');
    ok(!hrefs.some(h => /^javascript:/i.test(h)), '伪协议链接被拦截');
    ok(hrefs.filter(h => h === '#').length >= 2, '被拦的链接降级为 #', hrefs.filter(h => h === '#').length + ' 个');
    ok(d.querySelectorAll('a[href^="javascript:"]').length === 0, '全站不存在 javascript: 链接');
    dom.window.close();
  }

  /* ④ 导入投毒 */
  console.log('\n④ 收藏导入');
  {
    const env = boot('https://x.test/');
    await sleep(2900);
    const dom = env.dom;
    const w = dom.window, d = w.document;
    const input = d.getElementById('favFile');
    const imp = obj => {
      const f = new w.File([JSON.stringify(obj)], 'f.json', { type: 'application/json' });
      Object.defineProperty(input, 'files', { value: [f], configurable: true });
      input.dispatchEvent(new w.Event('change', { bubbles: true }));
    };
    imp({ ids: { __proto__: { polluted: 1 }, length: 0 } });
    await sleep(400);
    ok(({}).polluted === undefined, '对象原型未被污染');
    imp({ ids: ['__proto__', 'constructor', ''] });
    await sleep(400);
    ok(Number(d.getElementById('favCount').textContent) === 0, '非法 id 不进入收藏', d.getElementById('favCount').textContent);
    ok(env.errs.length === 0, '无脚本错误', env.errs.slice(0, 2).join(' | ') || '无');
    dom.window.close();
  }

  /* ⑤ 存储写入失败不该让页面崩 */
  console.log('\n⑤ 存储配额耗尽');
  {
    const env = boot('https://x.test/', null, w => {
      w.localStorage.setItem = () => { throw new Error('QuotaExceededError'); };
    });
    await sleep(2900);
    const dom = env.dom;
    const d = dom.window.document;
    d.querySelector('#phoneGrid [data-fav]')?.click();
    const sl = d.getElementById('bw-影像');
    if (sl) { sl.value = '80'; sl.dispatchEvent(new dom.window.Event('input', { bubbles: true })); }
    await sleep(500);
    ok(d.querySelectorAll('#phoneGrid .phone-card').length > 0, '写入失败后列表仍可渲染', d.querySelectorAll('#phoneGrid .phone-card').length + ' 张');
    ok(env.errs.length === 0, '无脚本错误', env.errs.slice(0, 2).join(' | ') || '无');
    dom.window.close();
  }

  console.log(`\n${pass} 通过 / ${fail} 失败`);
  process.exit(fail ? 1 : 0);
})();
