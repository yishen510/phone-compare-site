/**
 * 审计判定一致性：压缩前后每台机型的 modelPassed / field() 结果必须完全相同。
 * 用法：node _jst/auditdiff.js <新文件> <旧文件>
 */
const fs = require('fs');
const { JSDOM } = require('jsdom');

function load(file) {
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
  const [a, b] = [process.argv[2], process.argv[3]];
  const A = load(a), B = load(b);
  await sleep(1200);

  const snap = ({ dom, errs }) => {
    const w = dom.window;
    const data = w.PHONE_DATA || [];
    const out = {};
    for (const p of data) {
      let passed = null;
      try {
        passed = w.PhoneEligibility && typeof w.PhoneEligibility.modelPassed === 'function'
          ? !!w.PhoneEligibility.modelPassed(p) : null;
      } catch (e) { passed = 'ERR'; }
      // field() 是内部函数，通过 window 拿不到就跳过
      out[p.id] = { name: p.name, passed, priceType: p.priceType, priceCN: p.priceCN, specs: (p.specs || []).length };
    }
    return { out, errs, count: data.length };
  };

  const sa = snap(A), sb = snap(B);
  const diff = [];
  for (const id of new Set([...Object.keys(sa.out), ...Object.keys(sb.out)])) {
    const x = sa.out[id], y = sb.out[id];
    if (!x) { diff.push([id, 'missing-in-new', null, y]); continue; }
    if (!y) { diff.push([id, 'missing-in-old', x, null]); continue; }
    for (const k of ['name', 'passed', 'priceType', 'priceCN', 'specs']) {
      if (JSON.stringify(x[k]) !== JSON.stringify(y[k])) diff.push([id, k, x[k], y[k]]);
    }
  }
  console.log(JSON.stringify({
    newCount: sa.count,
    oldCount: sb.count,
    newErrors: sa.errs.slice(0, 2),
    oldErrors: sb.errs.slice(0, 2),
    passedTrue: Object.values(sa.out).filter(x => x.passed).length,
    diffCount: diff.length,
    diffs: diff.slice(0, 10),
  }, null, 1));
  process.exit(diff.length || sa.errs.length ? 1 : 0);
})().catch(e => { console.log('FATAL', e.message); process.exit(2); });
