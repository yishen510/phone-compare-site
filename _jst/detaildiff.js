/**
 * 详情页文本一致性：抽样机型逐个打开详情，比对压缩前后的可见文案。
 * 用法：node _jst/detaildiff.js <新文件> <旧文件>
 */
const fs = require('fs');
const { JSDOM } = require('jsdom');

function mk(file) {
  const html = fs.readFileSync(file, 'utf8');
  const errs = [];
  const dom = new JSDOM(html, {
    runScripts: 'dangerously',
    url: 'https://yishen510.github.io/phone-compare-site/',
    pretendToBeVisual: true,
    beforeParse(w) {
      w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
      w.requestIdleCallback = cb => setTimeout(() => cb({ timeRemaining: () => 8 }), 0);
      w.scrollTo = () => {};
      w.HTMLElement.prototype.scrollIntoView = function () {};
      w.addEventListener('error', e => errs.push(String(e.message)));
    },
  });
  return { dom, errs };
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const A = mk(process.argv[2]), B = mk(process.argv[3]);
  await sleep(1400);

  const sample = (A.dom.window.PHONE_DATA || [])
    .filter((p, i) => i % 40 === 0)
    .map(p => p.id);
  // 再补几台有代表性的
  ['sam-25', 'huawei-nova-16-se', 'honor-magic7-rsr', 'xiaomi-m100'].forEach(id => {
    if (!sample.includes(id) && (A.dom.window.PHONE_DATA || []).some(p => p.id === id)) sample.push(id);
  });

  const grab = async (ctx, id) => {
    const { document } = ctx.dom.window;
    const btn = document.querySelector(`#phoneGrid [data-detail="${id}"]`);
    if (!btn) return 'NO_BUTTON';
    btn.click();
    await sleep(40);
    const modal = document.querySelector('#detailModal');
    const txt = modal ? modal.textContent.replace(/\s+/g, ' ').trim() : 'NO_MODAL';
    const close = document.querySelector('[data-close]');
    if (close) close.click();
    await sleep(15);
    return txt;
  };

  // 先确保卡片都画完
  for (const ctx of [A, B]) {
    const g = ctx.dom.window.document.getElementById('phoneGrid');
    for (let i = 0; i < 100 && g && g.dataset.painting !== '0'; i++) await sleep(30);
  }

  const diffs = [];
  for (const id of sample) {
    const ta = await grab(A, id);
    const tb = await grab(B, id);
    if (ta !== tb) diffs.push({ id, newLen: ta.length, oldLen: tb.length, newHead: ta.slice(0, 80), oldHead: tb.slice(0, 80) });
  }
  console.log(JSON.stringify({
    sample: sample.length,
    diffs: diffs.length,
    detail: diffs.slice(0, 5),
    newErrors: A.errs.slice(0, 2),
    oldErrors: B.errs.slice(0, 2),
  }, null, 1));
  process.exit(diffs.length || A.errs.length ? 1 : 0);
})().catch(e => { console.log('FATAL', e.message); process.exit(2); });
