/**
 * 性能基准：量化首屏、切换视图、筛选、排序、详情打开的开销。
 * 用法：node _jst/bench.js [file]
 */
const fs = require('fs');
const { JSDOM, VirtualConsole } = require('jsdom');

const file = process.argv[2] || 'D:/Codex/_deploy_phone/index.html';
const html = fs.readFileSync(file, 'utf8');

const t0 = Date.now();
const vc = new VirtualConsole();
const errs = [];
vc.on('jsdomError', e => errs.push(String(e.message)));

const dom = new JSDOM(html, {
  runScripts: 'dangerously',
  url: 'https://yishen510.github.io/phone-compare-site/',
  pretendToBeVisual: true,
  virtualConsole: vc,
  beforeParse(w) {
    w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
    w.requestIdleCallback = cb => setTimeout(() => cb({ timeRemaining: () => 8 }), 0);
    w.scrollTo = () => {};
    w.HTMLElement.prototype.scrollIntoView = function () {};
  },
});

const { window } = dom;
const { document } = window;
const q = s => document.querySelector(s);
const qa = s => [...document.querySelectorAll(s)];
const now = () => Number(window.performance.now()).toFixed(1);

/* 首帧探针：从脚本开始执行到第一张卡片出现的时间 */
const parseStart = Date.now();
let firstCardMs = null, fullCardMs = null;
const probe = setInterval(() => {
  const n = document.querySelectorAll('.phone-card').length;
  if (n > 0 && firstCardMs === null) firstCardMs = Date.now() - parseStart;
  if (n >= ((window.PHONE_DATA || []).length) && fullCardMs === null) fullCardMs = Date.now() - parseStart;
  if (fullCardMs !== null) clearInterval(probe);
}, 4);

const out = { file: file.split(/[\\/]/).pop(), htmlMB: +(html.length / 1048576).toFixed(2) };

setTimeout(() => {
  out.bootMs = Date.now() - t0;
  out.firstCardMs = firstCardMs;
  out.fullCardMs = fullCardMs;
  const data = window.PHONE_DATA || [];
  out.records = data.length;
  out.domNodes = document.getElementsByTagName('*').length;
  out.cards = qa('.phone-card').length;
  out.bootDomNodes = out.domNodes;

  // 数据体积分布
  const size = k => data.reduce((n, p) => n + (p[k] ? JSON.stringify(p[k]).length : 0), 0);
  out.dataMB = {
    total: +(JSON.stringify(data).length / 1048576).toFixed(2),
    specs: +(size('specs') / 1048576).toFixed(2),
    fieldAudit: +(size('fieldAudit') / 1048576).toFixed(2),
  };

  // 切换表格视图
  let t = window.performance.now();
  q('[data-view="table"]').click();
  out.tableMs = +(window.performance.now() - t).toFixed(1);
  out.tableRows = qa('.phone-table tbody tr').length;
  out.tableDomNodes = document.getElementsByTagName('*').length;

  // 排序（点两次）
  t = window.performance.now();
  q('.th-sort-btn[data-sort-col="price"]').click();
  out.sortMs = +(window.performance.now() - t).toFixed(1);
  t = window.performance.now();
  q('.th-sort-btn[data-sort-col="year"]').click();
  out.sort2Ms = +(window.performance.now() - t).toFixed(1);

  // 筛选：勾一个定位
  q('[data-view="cards"]').click();
  const box = q('input[name="type"][value="中端影像"]');
  t = window.performance.now();
  if (box) { box.checked = true; box.dispatchEvent(new window.Event('change', { bubbles: true })); }
  out.filterMs = +(window.performance.now() - t).toFixed(1);
  out.filterCards = qa('.phone-card').length;

  // 搜索（逐字输入 3 次）
  if (box) { box.checked = false; box.dispatchEvent(new window.Event('change', { bubbles: true })); }
  const search = q('#search');
  if (search) {
    t = window.performance.now();
    ['华', '华为', 'HUAWEI Mate'].forEach(v => {
      search.value = v;
      search.dispatchEvent(new window.Event('input', { bubbles: true }));
    });
    out.searchMs = +(window.performance.now() - t).toFixed(1);
    out.searchCards = qa('.phone-card').length;
    search.value = '';
    search.dispatchEvent(new window.Event('input', { bubbles: true }));
  }

  // 详情打开（带 50+ 项 specs 的机型）
  const heavy = data.slice().sort((a, b) => ((b.specs || []).length) - ((a.specs || []).length))[0];
  const btn = q(`#phoneGrid [data-detail="${heavy.id}"]`);
  if (btn) {
    t = window.performance.now();
    btn.click();
    out.detailMs = +(window.performance.now() - t).toFixed(1);
    out.detailSpecRows = qa('#detailModal .spec-row, #detailModal tr').length;
    q('[data-close]').click();
  }

  out.errors = errs.slice(0, 3);
  console.log(JSON.stringify(out, null, 1));
  process.exit(0);
}, 1500);
