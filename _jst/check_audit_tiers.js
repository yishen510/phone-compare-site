/**
 * 核验度与去向：卡片/详情的「已核 N/9」标记，以及"看同价位已核验机型"的筛选闭环。
 *
 * 背景：493 台里只有 4 台通过九字段审核，其余详情页原本只写"不能参与排名"。
 * 现在要验证三件事：
 *   ① 卡片上的徽标数与数据里的已核字段数一致；没有已核字段的卡片不显示徽标
 *   ② 未通过准入的详情页给出「差几项 / 能做什么 / 下一步」，且不再只有否定句
 *   ③ 点「看同价位已核验的 N 台」后，列表条数必须等于 N，且能被一键撤销
 *
 * 用法：node _jst/check_audit_tiers.js [index.html]
 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');
let shim = () => {};
try { shim = require('./fetch_shim'); } catch (e) { /* 无 shim 时用内置 fetch */ }

const FILE = process.argv[2] || 'index.html';
const HTML = fs.readFileSync(FILE, 'utf8');
const sleep = ms => new Promise(r => setTimeout(r, ms));
let pass = 0, fail = 0;
const ok = (c, n, d) => { if (c) { pass++; console.log('  PASS ' + n + (d ? '  → ' + d : '')); } else { fail++; console.log('  FAIL ' + n + (d ? '  → ' + d : '')); } };

const boot = (url) => new JSDOM(HTML, {
  runScripts: 'dangerously', url, pretendToBeVisual: true,
  beforeParse(w) {
    w.matchMedia = q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} });
    w.requestIdleCallback = cb => setTimeout(() => cb({ timeRemaining: () => 8 }), 0);
    w.scrollTo = () => {};
    w.HTMLElement.prototype.scrollIntoView = function () {};
    shim(w);
  },
});

(async () => {
  /* ① 卡片徽标 */
  console.log('\n① 卡片核验度');
  {
    const dom = boot('https://x.test/');
    await sleep(2600);
    const w = dom.window, d = w.document;
    const data = w.PHONE_DATA || [];
    const badged = d.querySelectorAll('#phoneGrid .audit-badge');
    ok(badged.length > 0, '卡片上出现核验徽标', `${badged.length} 个（首页 ${d.querySelectorAll('#phoneGrid .phone-card').length} 张卡）`);

    /* 徽标数字必须等于数据里的已核字段数，不能是随手写的常量 */
    const first = badged[0];
    const card = first.closest('.phone-card');
    const name = card.querySelector('h3').textContent.trim();
    const rec = data.find(x => x.name === name);
    const expect = rec ? (rec.auditVerified || 0) : -1;
    const shown = Number((first.textContent.match(/(\d+)\s*\/\s*9/) || [])[1]);
    ok(expect > 0 && shown === expect, '徽标数字与已核字段数一致', `${name}：显示 ${shown}，数据 ${expect}`);

    const zeroHasBadge = [...d.querySelectorAll('#phoneGrid .phone-card')].some(c => {
      const n2 = c.querySelector('h3').textContent.trim();
      const r2 = data.find(x => x.name === n2);
      return r2 && !(r2.auditVerified || 0) && c.querySelector('.audit-badge');
    });
    ok(!zeroHasBadge, '零核验的卡片不显示徽标（避免整屏否定标签）');
    dom.window.close();
  }

  /* ②③ 详情说明与筛选闭环 */
  console.log('\n② 未通过准入的详情说明');
  {
    /* 样本动态选：取一台"核了一部分但没过审"的机型。
       写死某台会在它被补齐后失效（osta-o1-pro 就是这么变成 9/9 的）。 */
    let partialId = null;
    {
      const probe = boot('https://x.test/');
      await sleep(2400);
      const data = probe.window.PHONE_DATA || [];
      const cand = data.find(x => (x.auditVerified || 0) > 0 && (x.auditVerified || 0) < 9
        && x.auditStatus !== 'verified' && x.priceCN);
      partialId = cand ? cand.id : null;
      probe.window.close();
    }
    ok(!!partialId, '找到部分核验的样本机型', partialId || '无（可能已全部补齐）');
    const dom = boot('https://x.test/?model=' + (partialId || 'honor-magic9'));
    await sleep(2900);
    const w = dom.window, d = w.document;
    const badge = d.querySelector('.audit-line .audit-badge');
    ok(!!badge && /已核\s*\d+\s*\/\s*9/.test(badge.textContent), '标题下有核验度徽标', badge ? badge.textContent.trim() : '无');

    const note = d.querySelector('.audit-note');
    ok(!!note, '出现核验说明块');
    const text = note ? note.textContent.replace(/\s+/g, '') : '';
    ok(/已核验\d+\/9项/.test(text), '说明里写清已核几项', text.slice(0, 24));
    ok(/其余\d+项/.test(text), '说明里写清差几项');
    ok(/不进入推荐榜/.test(text), '说明里交代了不能做什么');
    ok(/可以查看来源、加入对比/.test(text), '说明里交代了能做什么');

    const cta = d.querySelector('.audit-cta[data-band]');
    const ctaN = cta ? Number((cta.textContent.match(/(\d+)\s*台/) || [])[1]) : -1;
    ok(!!cta && ctaN >= 0, '给出了下一步入口', cta ? cta.textContent.trim() : '无');

    if (cta) {
      cta.click();
      await sleep(900);
      ok(d.getElementById('detailModal').hidden, '点击后弹层关闭');
      const cnt = Number(d.getElementById('resultCount').textContent);
      ok(cnt === ctaN, '列表条数等于提示的台数', `${cnt} vs ${ctaN}`);
      const chip = d.querySelector('[data-af="onlyIds"]');
      ok(!!chip, '筛选条出现可撤销的条件', chip ? chip.textContent.trim() : '无');
      if (chip) {
        chip.click();
        await sleep(700);
        ok(Number(d.getElementById('resultCount').textContent) > cnt, '撤销后恢复全量', d.getElementById('resultCount').textContent);
      }
    }
    dom.window.close();
  }

  /* ④ 通过准入的机型不该出现"差几项" */
  console.log('\n③ 已通过准入的机型');
  {
    const dom = boot('https://x.test/?model=honor-magic9');
    await sleep(2900);
    const d = dom.window.document;
    const badge = d.querySelector('.audit-line .audit-badge');
    ok(badge && /9\s*\/\s*9/.test(badge.textContent), '徽标显示 9/9', badge ? badge.textContent.trim() : '无');
    ok(!d.querySelector('.audit-note'), '不出现"差几项"说明块');
    ok(!!d.querySelector('.modal-warning.is-ok'), '改为通过准入的肯定说明');
    dom.window.close();
  }

  /* ④ 豁免：允许，但不能滥用 */
  console.log('\n④ 字段豁免');
  {
    const dom = boot('https://x.test/');
    await sleep(2600);
    const w = dom.window, P = w.PhoneEligibility;
    const data = w.PHONE_DATA || [];
    const ex = data.find(x => (x.fieldExemptions || []).length > 0);
    ok(!!ex, '存在登记了豁免的机型', ex ? ex.name : '无');
    if (ex) {
      ok(P.modelPassed(ex), '合法豁免的机型通过准入', `${ex.auditVerified}/9 已核 + ${ex.fieldExemptions.length} 项豁免`);
      const noEx = { ...ex, fieldExemptions: [] };
      ok(!P.modelPassed(noEx), '去掉豁免后不再通过（说明豁免是必要条件而非装饰）');
      const core = { ...ex, fieldExemptions: [{ field: '屏幕', reason: '厂商没有写屏幕参数所以无法核对', decidedAt: '2026-12-01' }] };
      ok(!P.modelPassed(core), '核心字段（屏幕）不可豁免');
      const vague = { ...ex, fieldExemptions: [{ field: '正式发布/开售日期', reason: '没查到', decidedAt: '2026-12-01' }] };
      ok(!P.modelPassed(vague), '理由过短的豁免不被承认');
    }
    dom.window.close();
  }

  /* ⑤ 界面文案：8+1 不能写成"9 项全核" */
  console.log('\n⑤ 豁免在界面上的说法');
  {
    const dom0 = boot('https://x.test/');
    await sleep(2400);
    const exId = ((dom0.window.PHONE_DATA || []).find(x => (x.fieldExemptions || []).length > 0) || {}).id;
    dom0.window.close();
    if (exId) {
      const dom = boot('https://x.test/?model=' + exId);
      await sleep(2800);
      const d = dom.window.document;
      const okBox = d.querySelector('.modal-warning.is-ok');
      const txt = okBox ? okBox.textContent.replace(/\s+/g, '') : '';
      ok(/按豁免处理/.test(txt), '过审提示写明豁免项', txt.slice(0, 40));
      ok(!/9项关键参数均已核验/.test(txt), '不把 8+1 说成 9 项全核');
      const line = (d.querySelector('.audit-line') || {}).textContent.replace(/\s+/g, '') || '';
      ok(/按豁免处理/.test(line), '标题下也标出豁免', line.slice(0, 30));
      dom.window.close();
    } else ok(false, '未找到豁免样本，跳过界面断言');
  }

  console.log(`\n${pass} 通过 / ${fail} 失败`);
  process.exit(fail ? 1 : 0);
})().catch(e => { console.log('探针异常', e && e.message); process.exit(1); });
