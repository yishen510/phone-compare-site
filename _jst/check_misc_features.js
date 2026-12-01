/**
 * 补充功能测试：这四处此前没有任何用例覆盖——
 *   ① 详情「复制链接」是否真的把含机型 id 的地址写进剪贴板
 *   ② 详情「打印参数卡」是否调用 window.print
 *   ③ 卡片密度切换（舒适 / 紧凑）是否落到 .is-compact
 *   ④ 收藏导入（选文件 → FileReader → 合并 → 计数）
 *
 * 用法：node _jst/check_misc_features.js [html路径]
 */
const fs = require('fs');
const { JSDOM } = require('jsdom');
const shim = require('./fetch_shim');

const H = fs.readFileSync(process.argv[2] || 'index.html', 'utf8');
const errs = [];
let pass = 0, fail = 0;
const ok = (cond, name, detail) => {
  if (cond) { pass++; console.log('  PASS ' + name + (detail ? '  → ' + detail : '')); }
  else { fail++; console.log('  FAIL ' + name + (detail ? '  → ' + detail : '')); }
};
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const dom = new JSDOM(H, {
    runScripts: 'dangerously', url: 'https://x.test/', pretendToBeVisual: true,
    beforeParse(w) {
      w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
      w.requestIdleCallback = cb => setTimeout(() => cb({ timeRemaining: () => 8 }), 0);
      w.scrollTo = () => {};
      w.HTMLElement.prototype.scrollIntoView = function () {};
      w.addEventListener('error', x => errs.push(String(x.message)));
      shim(w);
    },
  });
  const w = dom.window, doc = w.document;

  /* 等首屏画完 */
  for (let i = 0; i < 60; i++) {
    await sleep(120);
    const g = doc.getElementById('phoneGrid');
    if (g && g.dataset.painting === '0' && g.querySelector('.phone-card')) break;
  }
  const grid = doc.getElementById('phoneGrid');

  /* ③ 密度 */
  console.log('\n③ 密度切换');
  doc.querySelector('[data-density="compact"]').click();
  await sleep(200);
  ok(grid.classList.contains('is-compact'), '紧凑模式落到 .is-compact');
  doc.querySelector('[data-density="roomy"]').click();
  await sleep(200);
  ok(!grid.classList.contains('is-compact'), '切回舒适移除 .is-compact');

  /* ① ② 详情里的复制链接与打印 */
  console.log('\n①② 复制链接 / 打印');
  let copied = null, printed = 0;
  Object.defineProperty(w.navigator, 'clipboard', {
    value: { writeText: t => { copied = t; return Promise.resolve(); } }, configurable: true,
  });
  w.print = () => { printed++; };

  const firstCard = grid.querySelector('[data-detail]');
  const id = firstCard.dataset.detail;
  firstCard.click();
  await sleep(900);
  const modal = doc.getElementById('detailModal');
  ok(modal && !modal.hidden, '详情弹层已打开', id);

  doc.querySelector('[data-copy-link]').click();
  await sleep(300);
  ok(!!copied && copied.includes(id), '复制的链接含机型 id', String(copied || '').slice(-28));

  doc.querySelector('[data-print]').click();
  await sleep(200);
  ok(printed === 1, '打印按钮调用 window.print 一次', String(printed));

  modal.querySelector('[data-close]').click();
  await sleep(300);

  /* ④ 收藏导入 */
  console.log('\n④ 收藏导入');
  const ids = [...w.PHONE_DATA].slice(0, 2).map(p => p.id);
  const payload = JSON.stringify({ version: 1, count: ids.length, ids });
  const file = new w.File([payload], 'fav.json', { type: 'application/json' });
  const input = doc.getElementById('favFile');
  Object.defineProperty(input, 'files', { value: [file], configurable: true });
  input.dispatchEvent(new w.Event('change', { bubbles: true }));
  await sleep(700);

  const favCount = Number(doc.getElementById('favCount').textContent || 0);
  ok(favCount === ids.length, '导入后收藏计数正确', `${favCount}/${ids.length}`);

  /* 坏文件不能炸页面：给个缺 ids 的 JSON */
  const bad = new w.File(['{"version":1}'], 'bad.json', { type: 'application/json' });
  Object.defineProperty(input, 'files', { value: [bad], configurable: true });
  input.dispatchEvent(new w.Event('change', { bubbles: true }));
  await sleep(500);
  ok(Number(doc.getElementById('favCount').textContent || 0) === ids.length, '非法文件被拒绝且不改变收藏');
  ok(errs.length === 0, '全程无脚本报错', errs.slice(0, 2).join(' | '));

  /* ⑤ 深链与状态还原：复制链接按钮承诺"打开直达详情"，这条路径必须自己验一遍 */
  console.log('\n⑤ 深链还原');
  {
    const cases = [
      ['?model=honor-magic9', d => {
        const m = d.getElementById('detailModal');
        return !m.hidden && /Magic9/.test(m.textContent);
      }, '?model= 直达详情'],
      ['?model=no-such-model', d => d.getElementById('detailModal').hidden, '错误 model 不弹层、不报错'],
      ['?q=Magic9&view=table', d => d.getElementById('resultCount').textContent === '3'
        && d.querySelectorAll('#phoneGrid table.phone-table').length === 1, '?q + ?view 同时还原'],
    ];
    for (const [qs, check, name] of cases) {
      const sub = new JSDOM(H, {
        runScripts: 'dangerously', url: 'https://x.test/' + qs, pretendToBeVisual: true,
        beforeParse(w2) {
          w2.matchMedia = w2.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
          w2.requestIdleCallback = cb => setTimeout(() => cb({ timeRemaining: () => 8 }), 0);
          w2.scrollTo = () => {};
          w2.HTMLElement.prototype.scrollIntoView = function () {};
          shim(w2);
        },
      });
      for (let i = 0; i < 40; i++) {
        await sleep(120);
        const g = sub.window.document.getElementById('phoneGrid');
        if (g && g.dataset.painting === '0') break;
      }
      await sleep(400);
      ok(check(sub.window.document), name, qs);
      sub.window.close();
    }
  }

  /* ⑥ Esc 关闭详情 */
  {
    const first = grid.querySelector('[data-detail]');
    first.click();
    await sleep(700);
    const m = doc.getElementById('detailModal');
    ok(!m.hidden, 'Esc 用例：详情已打开');
    doc.dispatchEvent(new w.KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
    await sleep(300);
    ok(m.hidden, 'Esc 关闭详情');
  }

  /* ⑦ 价格来源：有价必带源，且来源类型必须标出来 */
  console.log('\n⑦ 价格来源');
  {
    const priced = (w.PHONE_DATA || []).filter(r => r.priceType === 'official_starting_price');
    ok(priced.length > 0, '库内存在官方起售价机型', `${priced.length} 台`);
    const noSrc = priced.filter(r => !r.priceSource || r.priceSource.slice(0,8) !== 'https://');
    ok(noSrc.length === 0, '每台有价机型都带 https 来源', noSrc.map(r => r.id).join(',') || '全部带源');

    /* 详情里的链接必须写明来源类型，否则用户会默认它是官方定价页 */
    const sub = new JSDOM(H, {
      runScripts: 'dangerously', url: 'https://x.test/?model=' + priced[0].id, pretendToBeVisual: true,
      beforeParse(w2) {
        w2.matchMedia = w2.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
        w2.requestIdleCallback = cb => setTimeout(() => cb({ timeRemaining: () => 8 }), 0);
        w2.scrollTo = () => {}; w2.HTMLElement.prototype.scrollIntoView = function () {}; shim(w2);
      },
    });
    await sleep(2200);
    const link = sub.window.document.querySelector('#detailModal .quote-link');
    ok(!!link && /（厂商官网|媒体报道）|厂商官网|媒体报道/.test(link.textContent), '来源链接标注了类型', link ? link.textContent.trim() : '无链接');

    const priceBox = sub.window.document.querySelector('#detailModal .price-now') || sub.window.document.querySelector('#detailModal .price-sub');
    ok(priceBox && !/第三方核验|价格字段/.test(priceBox.textContent), '价格区不再把核验方式写成来源', priceBox ? priceBox.textContent.trim().slice(0,26) : '无价格区');
    sub.window.close();
  }

  /* ⑧ 边界处理：区间颠倒、导出公式注入 */
  console.log('\n⑧ 边界处理');
  {
    const lo = doc.getElementById('priceMin'), hi = doc.getElementById('priceMax');
    lo.value = '8000'; lo.dispatchEvent(new w.Event('input', { bubbles: true }));
    hi.value = '3000'; hi.dispatchEvent(new w.Event('change', { bubbles: true }));
    await sleep(700);
    ok(lo.value === '3000' && hi.value === '8000', '区间填反后输入框被纠正', `${lo.value}–${hi.value}`);
    const label = (doc.getElementById('priceRangeLabel') || {}).textContent || '';
    ok(/3,000/.test(label) && /8,000/.test(label), '区间标签与实际筛选一致', label);
    lo.value = ''; hi.value = ''; lo.dispatchEvent(new w.Event('input', { bubbles: true }));
    await sleep(500);

    /* CSV 注入：字段以 = 开头时导出必须前置单引号，否则 Excel 会当公式执行 */
    const target = w.PHONE_DATA.find(x => x.id === 'honor-magic9');
    const oldName = target.name;
    target.name = '=1+1';
    let blob = null;
    w.URL.createObjectURL = b => { blob = b; return 'blob:x'; };
    w.URL.revokeObjectURL = () => {};
    doc.getElementById('exportCatalogBtn').click();
    await sleep(600);
    const csv = blob && blob.text ? await blob.text() : '';
    const firstCell = (csv.split('\r\n').find(l => l.includes('1+1')) || ',').split(',')[0];
    ok(firstCell === "'=1+1", '导出对 = 开头字段做了转义', firstCell);
    target.name = oldName;
  }

  console.log(`\n${pass} 通过 / ${fail} 失败`);
  dom.window.close();
  process.exit(fail ? 1 : 0);
})();
