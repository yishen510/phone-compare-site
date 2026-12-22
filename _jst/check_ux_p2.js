/**
 * 体验补丁回归：① 待核机型提示与纳入开关 ② 详情加载失败可重试 ③ 弹层焦点管理。
 *
 * 为什么单独一个文件：这三项都不是"数据对不对"，而是"用户会不会被卡住"——
 * 价格筛选静默吃掉 26% 机型、弱网下详情永远空白、键盘用户 Tab 跑到遮罩后面，
 * 任何一个回退都不报错、只是悄悄变难用，必须靠断言守住。
 *
 * 用法：node _jst/check_ux_p2.js [index.html]
 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');

const HTML = fs.readFileSync(process.argv[2] || 'index.html', 'utf8');
const DETAIL_DIR = path.join(process.cwd(), 'data', 'detail');
const sleep = ms => new Promise(r => setTimeout(r, ms));
let pass = 0, fail = 0;
/* 夹具：仍只有第三方参考价的机型。数据一补齐写死机型就失效，所以每次动态取。 */
function pickThirdPartyFix(win) {
  return (win.PHONE_DATA || []).find(p => p.priceType === 'third_party_reference'
    && p.auditStatus !== 'verified' && p.auditStatus !== 'verified_press_price' && p.priceCN);
}
const ok = (cond, label, extra = '') => {
  if (cond) { pass++; console.log(`  PASS ${label}${extra ? '  → ' + extra : ''}`); }
  else { fail++; console.log(`  FAIL ${label}${extra ? '  → ' + extra : ''}`); }
};

function makeDom(opts = {}) {
  return new JSDOM(HTML, {
    runScripts: 'dangerously', url: 'https://x.test/', pretendToBeVisual: true,
    beforeParse(w) {
      w.matchMedia = w.matchMedia || (q => ({
        matches: false, media: q,
        addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {},
      }));
      w.requestIdleCallback = cb => setTimeout(() => cb({ timeRemaining: () => 8 }), 0);
      w.scrollTo = () => {};
      w.HTMLElement.prototype.scrollIntoView = function () {};
      /* 详情请求可控：failDetail=true 时一律失败，用来模拟弱网 */
      w.__apiHits = [];
      w.fetch = function (url) {
        if (String(url).includes('/api/')) w.__apiHits.push(String(url));
        const m = String(url).match(/data\/detail\/([^/?#]+)\.json/);
        if (!m) return Promise.resolve({ ok: false, status: 404, json: () => Promise.resolve(null) });
        if (w.__failDetail) return Promise.reject(new Error('offline'));
        try {
          const d = JSON.parse(fs.readFileSync(path.join(DETAIL_DIR, decodeURIComponent(m[1]) + '.json'), 'utf8'));
          return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(d) });
        } catch (e) {
          return Promise.resolve({ ok: false, status: 404, json: () => Promise.resolve(null) });
        }
      };
    },
  });
}

(async () => {
  /* ================= ① 未知值提示 ================= */
  console.log('\n① 待核机型提示');
  {
    const dom = makeDom();
    await sleep(2300);
    const { window } = dom, doc = window.document;
    const cnt = () => Number(doc.getElementById('resultCount').textContent);
    const hintEl = doc.getElementById('unknownHint');

    ok(hintEl && hintEl.hidden, '未开筛选时不显示提示');

    const mn = doc.getElementById('priceMin'), mx = doc.getElementById('priceMax');
    mn.value = '3000'; mn.dispatchEvent(new window.Event('input', { bubbles: true }));
    mx.value = '4000'; mx.dispatchEvent(new window.Event('input', { bubbles: true }));
    await sleep(400);

    const base = cnt();
    const shown = hintEl && !hintEl.hidden;
    const num = shown ? Number((hintEl.textContent.match(/(\d+)\s*台/) || [])[1]) : 0;
    ok(shown, '设价格区间后出现提示', hintEl ? hintEl.textContent.trim().slice(0, 40) : '无节点');
    ok(num > 0, '提示里给出了被挡掉的台数', String(num));

    const btn = hintEl.querySelector('button');
    btn.click();
    await sleep(400);
    ok(cnt() === base + num, '点「一并纳入」后结果数正好加上该台数', `${base} + ${num} → ${cnt()}`);
    ok(/已纳入/.test(hintEl.textContent) && hintEl.querySelector('button'), '纳入后仍可撤销');

    hintEl.querySelector('button').click();
    await sleep(400);
    ok(cnt() === base, '点「只看有数据的」后回到原结果数', String(cnt()));
    dom.window.close();
  }

  /* ================= ② 详情失败可重试 ================= */
  console.log('\n② 详情加载失败与重试');
  {
    const dom = makeDom();
    const w = dom.window, doc = w.document;
    const settle = async () => {
      for (let i = 0; i < 400; i++) {
        const g = doc.getElementById('phoneGrid');
        if (g && g.dataset.painting === '0') return;
        await sleep(20);
      }
    };
    for (let i = 0; i < 60; i++) {
      if (doc.querySelector('#phoneGrid [data-detail]')) break;
      await sleep(200);
    }
    await settle();

    /* 榜单初始化会预取「已过审」机型的规格，这些机器再打开不会发请求。
       2026-12-12 改：别再从首屏卡片里挑 —— 首屏 24 张现在全是已过审机型（被预取过），
       挑谁都不会发请求，测试就失效了。改成从 PHONE_DATA 里直接取一台未过审的，
       用搜索框把它筛出来再点。 */
    const gated = new Set((w.PHONE_DATA || [])
      .filter(p => w.PhoneEligibility && w.PhoneEligibility.modelPassed(p))
      .map(p => p.id));
    const target = (w.PHONE_DATA || []).find(p => !gated.has(p.id) && p.name);
    ok(!!target, '库里有未过审机型可作弱网样本', target ? target.name : '—');

    const si = doc.getElementById('searchInput');
    si.value = target.name;
    si.dispatchEvent(new w.Event('input', { bubbles: true }));
    await sleep(350); await settle();

    const id = target.id;
    const card = doc.querySelector(`#phoneGrid [data-detail="${id}"]`);
    ok(!!card, '搜索能定位到该机型卡片', target.name);
    w.__failDetail = true;                          // 先让详情请求失败
    card.click();
    await sleep(900);

    const modal = doc.getElementById('detailModal');
    ok(modal && !modal.hidden, '弱网下详情仍能打开（不卡死）');
    const retry = modal.querySelector('[data-dl-retry]');
    ok(!!retry, '出现「重新载入规格」按钮', id);

    w.__failDetail = false;                         // 网络恢复
    if (retry) retry.click();
    await sleep(900);
    const groups = doc.querySelectorAll('#detailModal .spec-group').length;
    ok(groups > 0, '点重试后规格成功渲染', `${groups} 组`);
    ok(!doc.querySelector('#detailModal [data-dl-retry]'), '成功后重试按钮消失', id);
    w.close();
  }

  /* ================= ③ 弹层焦点 ================= */
  console.log('\n③ 弹层焦点管理');
  {
    const dom = makeDom();
    await sleep(2300);
    const { window } = dom, doc = window.document;
    const trigger = doc.querySelector('#phoneGrid [data-detail]');
    trigger.focus();
    trigger.click();
    await sleep(700);

    const modal = doc.getElementById('detailModal');
    const inside = modal.contains(doc.activeElement);
    ok(inside, '打开后焦点进入弹层', doc.activeElement.className || doc.activeElement.tagName);

    /* 把焦点放到最后一个可聚焦元素，按 Tab 应回到第一个（不跑出弹层） */
    const sel = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
    const items = [...modal.querySelectorAll(sel)].filter(el => !el.hasAttribute('hidden') && !el.closest('[hidden]'));
    const lastEl = items[items.length - 1], firstEl = items[0];
    lastEl.focus();
    doc.dispatchEvent(new window.KeyboardEvent('keydown', { key: 'Tab', bubbles: true }));
    ok(doc.activeElement === firstEl, 'Tab 从最后一项回到第一项（焦点不逃出弹层）');

    doc.getElementById('detailModal').querySelector('[data-close]').click();
    await sleep(300);
    ok(doc.activeElement === trigger, '关闭后焦点回到触发按钮');
    dom.window.close();
  }

  /* ================= ④ 输入防抖与列表一致性 ================= */
  console.log('\n④ 输入防抖 / 列表一致性');
  {
    const dom = makeDom();
    await sleep(2300);
    const { window } = dom, doc = window.document;
    const cnt = () => Number(doc.getElementById('resultCount').textContent);
    const total = cnt();

    const yf = doc.getElementById('yearFrom');
    yf.value = '2024'; yf.dispatchEvent(new window.Event('input', { bubbles: true }));
    await sleep(60);
    yf.value = '2025'; yf.dispatchEvent(new window.Event('input', { bubbles: true }));  // 连打两位
    await sleep(450);                                                    // 等防抖落地
    const after = cnt();
    ok(after < total && after > 0, '年份输入防抖后仍正确生效', `${total} → ${after}`);

    /* 列表与计数必须一致：签名算错时会出现「计数变了但卡片没换」的假象 */
    const cards = doc.querySelectorAll('#phoneGrid .phone-card').length;
    const shown = Math.min(Number(doc.getElementById('resultCount').textContent), 24);
    ok(cards === shown, '首屏卡片数与「应显示数」严格相等', `${cards} 张 / 期望 ${shown}`);
    dom.window.close();
  }

  /* ================= ⑤ 全局错误兜底 ================= */
  console.log('\n⑤ 运行时错误兜底');
  {
    const dom = makeDom();
    await sleep(2300);
    const { window } = dom, doc = window.document;
    const toastEl = doc.getElementById('toast');
    window.dispatchEvent(new window.Event('error'));
    await sleep(200);
    ok(toastEl && /没成功|刷新/.test(toastEl.textContent), '脚本异常时给出可见提示', toastEl ? toastEl.textContent.trim() : '无 toast 节点');
    dom.window.close();
  }

  /* ================= ⑥ 价格口径标签 ================= */
  console.log('\n⑥ 价格口径标签');
  {
    const dom = makeDom();
    await sleep(2300);
    const { window } = dom, doc = window.document;
    const search = async q => {
      const i = doc.getElementById('searchInput');
      i.value = q; i.dispatchEvent(new window.Event('input', { bubbles: true }));
      await sleep(450);
    };
    const labelOf = async (q, id) => {
      await search(q);
      const el = doc.querySelector(`[data-detail="${id}"]`);
      if (!el) return '';
      el.click(); await sleep(800);
      const m = doc.getElementById('detailModal');
      const tag = m.querySelector('.price-tag');
      return tag ? tag.textContent.trim() : '';
    };
    /* 价格只留一个口径：官方起售价。不再按 priceType 分多种标签。 */
    const startLabel = await labelOf('Mate 90 Air', 'hua-mate90air');
    ok(startLabel === '官方起售价', 'official_starting_price 显示「官方起售价」', startLabel);
    const msrpLabel = await labelOf('Mate X8', 'hua-matex8');
    ok(msrpLabel === '官方起售价', 'official_launch_msrp 同样显示「官方起售价」', msrpLabel);
    const noneLabel = await labelOf('iPhone 13', 'apple-13');
    ok(noneLabel === '官方起售价', '第三方参考价机型同样标「官方起售价」，数值位显示未公布', noneLabel);

    /* 字段级「待核验」不再逐行出现，改为顶部一句汇总 */
    const openDetail = async (name, id) => {
      const i = doc.getElementById('searchInput');
      i.value = name; i.dispatchEvent(new window.Event('input', { bubbles: true }));
      await sleep(450);
      const el = doc.querySelector(`[data-detail="${id}"]`);
      if (!el) return null;
      el.click(); await sleep(800);
      return doc.getElementById('detailModal');
    };
    /* 夹具要动态取：曾经用 iPhone 13 代表「只有第三方参考价」，2026-12-08 它已补官方价，
       写死机型会随数据补齐而失效。这里挑一台仍属 third_party_reference 且未过审的。 */
    const tpFix = pickThirdPartyFix(window);
    const m1 = await openDetail(tpFix.name, tpFix.id);
    const t1 = m1.textContent.replace(/\s+/g, '');
    ok(!t1.includes('待核验'), '未核验字段不再逐行显示「待核验」');
    ok((m1.querySelector('.price-number') || { textContent: '' }).textContent.trim() === '未公布',
      '没有官方定价时数值位写「未公布」而非破折号');
    ok(!!m1.querySelector('.detail-audit-note'), '改为顶部一句汇总提示',
      (m1.querySelector('.detail-audit-note') || { textContent: '' }).textContent.slice(0, 22));
    m1.querySelector('[data-close]').click(); await sleep(250);

    const m2 = await openDetail('Magic9', 'honor-magic9');
    ok(!m2.querySelector('.detail-audit-note'), '九字段全核验的机型不显示汇总提示');
    dom.window.close();
  }

  /* ================= ⑦ 报价层收缩 ================= */
  console.log('\n⑦ 报价层收缩');
  {
    const dom = makeDom();
    await sleep(2400);
    const { window } = dom, doc = window.document;

    const btn = doc.getElementById('quoteQueryBtn');
    ok(btn && btn.style.display === 'none', '批量查询报价按钮已隐藏', btn ? btn.style.display : '无节点');
    ok(!doc.getElementById('phoneGrid').textContent.includes('未查询'), '卡片不再出现「未查询」占位');

    const st = doc.getElementById('priceApiStatus');
    const stText = st ? st.textContent.replace(/\s+/g, '') : '';
    ok(/当前不提供渠道报价/.test(stText), '状态块改为实话实说', stText.slice(0, 24));
    ok(!/等待服务器响应|连不上服务/.test(stText), '状态块不再显示「等待/连不上」');

    await sleep(200);
    ok(window.__apiHits.length === 0, '首屏后不再探测报价后端', `${window.__apiHits.length} 次请求`);

    /* 透明度区不能还写着「会显示人工快照」——库里唯一的快照缺 SKU 和来源，达不到展示标准 */
    const src = doc.getElementById('sources');
    const srcText = src ? src.textContent.replace(/\s+/g, '') : '';
    ok(!/会显示少量限期的公开商品页人工快照/.test(srcText), '透明度段落不再承诺展示人工快照');
    dom.window.close();
  }

  /* ================= ⑧ 准入样本与推荐面板 ================= */
  console.log('\n⑧ 准入样本');
  {
    const dom = makeDom();
    await sleep(2400);
    const { window } = dom, doc = window.document;
    const ids = ['honor-magic9', 'honor-magic9pm', 'honor-magic9-ultra', 'honor-win2'];

    const cands = window.PhoneEligibility.recommendationCandidates(window.PHONE_DATA || []);
    const gotIds = cands.map(p => p.id);
    ok(ids.every(id => gotIds.includes(id)), '四款样本通过九字段准入', `候选 ${cands.length} 台`);
    /* 准入分两档：官方价（verified）与媒体价（verified_press_price）。
       媒体价机型必须真的只有价格一项走了媒体口径，不能顺手放宽硬件字段。
       媒体价字段状态有两个合法值：两家媒体一致，以及 AUDIT_POLICY「电商官方旗舰店 +
       一家资讯源」放宽档——后者证据弱一档，但同属媒体价准入，别把它判成违规。 */
    ok(cands.every(p => ['verified','verified_press_price'].includes(p.auditStatus) && p.eligibleForRanking && p.eligibleForRecommendation),
      '准入记录的资格标志一致');
    const PRESS_FIELD_STATUSES = ['cross_checked_press_reports', 'cross_checked_retail_and_press'];
    ok(cands.filter(p => p.auditStatus === 'verified_press_price').every(p => {
      const fa = p.fieldAudit || [];
      const press = fa.filter(a => PRESS_FIELD_STATUSES.includes(a.status));
      return press.length === 1 && press[0].field === '官方首发起售价' && (press[0].sourceUrls || []).length >= 2;
    }), '媒体价机型只有价格一项走媒体口径且来源 ≥2 家');

    const cardPill = async id => {
      const i = doc.getElementById('searchInput');
      i.value = 'Magic9'; i.dispatchEvent(new window.Event('input', { bubbles: true }));
      await sleep(450);
      /* 前三名区块也有 data-detail，必须限定在列表网格里，否则会拿到卡片外的按钮 */
      const el = doc.querySelector(`#phoneGrid [data-detail="${id}"]`);
      const card = el && el.closest('.phone-card');
      return card ? card.querySelector('.audit-pill').textContent.trim() : '';
    };
    ok((await cardPill('honor-magic9')) === '审核通过', '卡片显示「审核通过」');

    /* 默认年份：只有合格样本进入正式推荐；换成 2024（无样本）必须退回参考排序并改口 */
    doc.querySelector('[data-priority="拍照视频"]').click();
    await sleep(120);
    doc.getElementById('applyRecommend').click();
    await sleep(600);
    const box = doc.getElementById('recommendResults');
    const head1 = (box.querySelector('.rec-head') || { textContent: '' }).textContent.replace(/\s+/g, '');
    const n1 = box.querySelectorAll('.rec-card').length;
    /* 两段式：正式候选只装准入样本，参考排序保留全库——否则选什么需求都是同几台 */
    const g1 = box.querySelector('.rec-group');
    const g1Names = g1 ? [...g1.querySelectorAll('h4')].map(h => h.textContent) : [];
    const g1Cards = g1 ? g1.querySelectorAll('.rec-card').length : 0;
    ok(g1 && /正式候选/.test(g1.querySelector('h5').textContent), '第一段是「正式候选」');
    /* 同系列会折叠：展示数 + 折叠数 必须等于准入样本总数，一台都不能凭空消失 */
    const foldN = Number((g1.querySelector('h5 span').textContent.match(/另有\s*(\d+)\s*款/) || [])[1] || 0);
    /* 标称款数 + 折叠款数 = 准入总数；再核渲染出的卡片数与标称是否一致。
       之前用标题节点数当"展示数"，卡片结构一改就会误报。 */
    const headN = Number((g1.querySelector('h5 span').textContent.match(/·\s*(\d+)\s*款/) || [])[1] || 0);
    ok(headN + foldN === cands.length, '正式候选 = 标称 + 同系列折叠', `${headN}+${foldN} / ${cands.length}`);
    ok(g1Cards === headN, '渲染卡片数与标称一致', `${g1Cards}/${headN}`);
    ok(g1Names.every(n => cands.some(p => p.name === n)), '展示的都是准入样本');
    ok(box.querySelectorAll('.rec-group').length === 2, '第二段是参考排序');

    const restNames = box.querySelectorAll('.rec-group')[1]
      ? [...box.querySelectorAll('.rec-group')[1].querySelectorAll('h4')].map(h => h.textContent) : [];
    ok(restNames.length > 0 && !restNames.some(n => g1Names.includes(n)), '参考排序不会重复正式候选', `${restNames.length} 款`);

    /* 换一个需求，参考段必须换人——这条直接盯着用户报的 bug */
    doc.querySelector('[data-priority="拍照视频"]').click();
    doc.querySelector('[data-priority="续航"]').click();
    await sleep(100);
    doc.getElementById('applyRecommend').click();
    await sleep(600);
    const rest2 = [...box.querySelectorAll('.rec-group')[1].querySelectorAll('h4')].map(h => h.textContent);
    ok(rest2[0] !== restNames[0], '换需求后参考排序会变化', `${restNames[0]} → ${rest2[0]}`);

    /* 打分要真的分得开：同系列三台的差异在潜望/电池/芯片代际上，
       如果权重只认"最大像素"或芯片名只认英文，这里就会并列或乱序 */
    const topOf = async need => {
      [...doc.querySelectorAll('[data-priority].selected')].forEach(b => b.click());
      await sleep(60);
      doc.querySelector(`[data-priority="${need}"]`).click();
      await sleep(80);
      doc.getElementById('applyRecommend').click();
      await sleep(500);
      const g = box.querySelector('.rec-group h4');
      return g ? g.textContent : '';
    };
    /* 按特征而非机型名断言：新增过审机型会改变首位（Pura X View 2 亿潜望已超过 Pro Max） */
    {
      /* 卡片不展示影像字段，只能拿首位机型名回数据里核对 */
      const raw = await topOf('拍照视频');
      const name = raw.replace(/^\s*\d+\s*/, '').trim();
      const rec = (window.PHONE_DATA || []).find(p => p.name === name);
      ok(!!rec && /潜望|长焦/.test(String(rec.camera || '')), '拍照首位是带潜望长焦的机型', name.slice(0, 24));
    }
    /* 同理按芯片档位断言：新增过审机型（如天玑 9500 / 骁龙 8 至尊版）会改变首位 */
    {
      const raw = await topOf('游戏性能');
      const name = raw.replace(/^\s*\d+\s*/, '').trim();
      const rec = (window.PHONE_DATA || []).find(p => p.name === name);
      ok(!!rec && /至尊|Elite|天玑\s*9[45]00/.test(String(rec.chip || '')), '游戏首位是旗舰芯片机型', name.slice(0, 24));
    }
    /* 同理按电池容量断言：原来写死「超能版」机型名，荣耀 X80 Pro Max 11000mAh 过审后首位换成它，
       断言就从"验行为"退化成"验数据巧合"。改成"首位必须是当前库内最大电池"。
       battery 字段是「11000mAh（典型值）/ 10690mAh（额定）」这种写法，取第一个 mAh 数。 */
    {
      const raw = await topOf('续航');
      const name = raw.replace(/^\s*\d+\s*/, '').trim();
      const rec = (window.PHONE_DATA || []).find(p => p.name === name);
      const mAhOf = v => {
        const m = String(v || '').match(/(\d{3,5})\s*mAh/i);
        return m ? Number(m[1]) : 0;
      };
      /* 只跟"已过审"的机型比：库里还有未过审的 12070mAh（荣耀 WIN RT2），它们不进排名 */
      const passed = (window.PHONE_DATA || []).filter(p =>
        p.eligibleForRanking === true || p.auditStatus === 'verified' || p.auditStatus === 'verified_press_price');
      const maxOf = passed.reduce((a, p) => Math.max(a, mAhOf(p.battery)), 0);
      ok(!!rec && mAhOf(rec.battery) >= maxOf, '续航首位是库内最大电池机型',
        rec ? `${mAhOf(rec.battery)}mAh / 库内最大 ${maxOf}mAh` : name.slice(0, 24));
    }

    /* 分数不能退化成"所有机型同一个数"——运存加分曾经因为读不到 specs 恒为 0，
       表现就是同一需求下 6 台分数完全一致。 */
    const scoreSet = new Set([...box.querySelectorAll('.rec-tags span')]
      .map(x => x.textContent.trim().split(/\s+/).pop()));
    ok(scoreSet.size >= 3, '同一需求下分数有区分度', `${scoreSet.size} 种取值`);

    /* 年份要动态挑：写死某年，一旦那年有机型过审（iPhone 16 是 2024-09），
       这条就从"验行为"退化成"验数据巧合"。 */
    const passFn = window.PhoneEligibility && window.PhoneEligibility.modelPassed;
    const gatedYears = new Set((window.PHONE_DATA || [])
      .filter(p => passFn && passFn(p))
      .map(p => String(p.year || p.launchMonth || p.launchDate || '').slice(0, 4)));
    /* 站点筛选按 year 字段；空态年份要从年份下拉的真实选项里挑，写死会随新增机型失效 */
    const yFrom = doc.getElementById('recYearFrom');
    const yearOptions = yFrom ? [...yFrom.options].map(o => o.value).filter(Boolean) : [];
    const emptyYear = yearOptions.find(y => !gatedYears.has(y));
    if (emptyYear) {
      const yf = doc.getElementById('recYearFrom'), yt = doc.getElementById('recYearTo');
      yf.value = emptyYear; yt.value = emptyYear;
      yf.dispatchEvent(new window.Event('change', { bubbles: true }));
      await sleep(500);
      const foot2 = (box.querySelector('.rec-foot') || { textContent: '' }).textContent.replace(/\s+/g, '');
      ok(!box.querySelector('.rec-group h5')
          || !/正式候选/.test(box.querySelector('.rec-group h5').textContent), '无样本年份不出现正式候选段', emptyYear);
      ok(/该年份区间暂无通过九字段核验的机型/.test(foot2), '无样本年份明确说明原因', foot2.slice(0, 30));
    } else {
      ok(true, '每个年份都有已核机型，跳过空态断言（属于数据已补齐，不是缺陷）');
    }

    /* 数据说明里要能直接看到是哪几台通过，否则「3 台」是个无法核对的数字 */
    const notesBtn = [...doc.querySelectorAll('button,a')].find(b => /数据说明/.test(b.textContent));
    notesBtn.click();
    await sleep(400);
    const nt = doc.getElementById('notesModal').textContent.replace(/\s+/g, '');
    const officialN = cands.filter(p => p.auditStatus !== 'verified_press_price').length;
    ok(new RegExp(`${officialN}台通过九字段官方核验`).test(nt), '数据说明给出官方价台数', String(officialN));
    if (officialN !== cands.length) ok(/媒体价/.test(nt), '数据说明标注了媒体价台数');
    ok(ids.every(id => {
      const p = (window.PHONE_DATA || []).find(x => x.id === id);
      /* nt 已去掉所有空白，机型名也要同样处理再比，否则「荣耀 Magic9」永远匹配不上 */
      return p && nt.includes(String(p.name).replace(/\s+/g, ''));
    }), '数据说明列出通过机型名称');

    /* 有了准入样本之后，「不输出正式排名」这类旧口径必须改口，否则和面板自相矛盾 */
    ok(!nt.includes('不输出正式排名'), '数据说明不再声称"不输出正式排名"');
    ok(nt.includes('正式候选仅限通过九字段核验'), '数据说明改为"正式候选仅限已核验机型"');
    const disc = doc.querySelector('.recommend-disclaimer');
    ok(disc && /正式候选/.test(disc.textContent), '推荐区免责声明同步改口');
    dom.window.close();
  }

  /* ================= ⑨ 导出只认官方口径 ================= */
  console.log('\n⑨ 导出');
  {
    const dom = makeDom();
    await sleep(2400);
    const { window } = dom, doc = window.document;
    let blob = null;
    window.URL.createObjectURL = b => { blob = b; return 'blob:x'; };
    window.URL.revokeObjectURL = () => {};

    doc.getElementById('exportCatalogBtn').click();
    await sleep(400);
    const csv = blob && blob.text ? await blob.text() : '';
    ok(/官方起售价\(元\)/.test(csv), '导出表头写「官方起售价(元)」');

    /* 列名叫官方起售价，就不能把第三方参考价塞进来；夹具同上，动态取 */
    const tp2 = pickThirdPartyFix(window);
    const line = csv.split('\r\n').find(l => l.startsWith(tp2.name + ','));
    const priceCell = line ? line.split(',')[12] : 'no-row';
    ok(priceCell === '', '第三方参考价机型导出价格留空', `"${priceCell}"`);
    dom.window.close();
  }

  /* ================= ⑩ 媒体价要真的显示出来 ================= */
  /* 媒体价机型曾经「标签写媒体口径首发价、数字位写未公布」，自相矛盾还丢信息；
     另外排序按 /^official_/ 把媒体价当缺值，会出现「卡片有数字、排序当它没有」。
     这两处口径必须共用 hasDisplayablePrice，谁改单边都会被这里拦下。 */
  console.log('\n⑩ 媒体价的展示与排序');
  {
    const dom = makeDom();
    await sleep(2400);
    const { window } = dom, doc = window.document;
    const input = doc.getElementById('searchInput');
    input.value = 'Pura 80';
    input.dispatchEvent(new window.Event('input', { bubbles: true }));
    await sleep(320);
    const nums = [...doc.querySelectorAll('#phoneGrid .phone-card .card-price strong')]
      .map(e => e.textContent.trim());
    ok(nums.length === 4 && nums.every(t => /^¥[\d,]+$/.test(t)),
      '媒体价机型卡片数字位写具体金额', nums.join(' | '));

    /* 注意：搜索过滤状态下结果按相关度排，不理会排序下拉，所以排序检查要先清空搜索。
       降序首页应当是全场最贵的那几张；媒体价若仍被当成缺值，会掉到「未公布」那一段里。 */
    input.value = '';
    input.dispatchEvent(new window.Event('input', { bubbles: true }));
    const sel = doc.getElementById('sortSelect');
    sel.value = 'priceDesc';
    sel.dispatchEvent(new window.Event('input', { bubbles: true }));
    await sleep(500);
    const cards = [...doc.querySelectorAll('#phoneGrid .phone-card')];
    const seq = cards.map(c => c.querySelector('.card-price strong').textContent.trim());
    const top = parseFloat(seq[0].replace(/[^\d.]/g, ''));
    ok(seq.every(t => { const n = parseFloat(t.replace(/[^\d.]/g, '')); return !isFinite(n) || n <= top; }),
      '价格降序：首页首张即最高价', seq[0]);
    const pressUnknown = cards.filter(c => /媒体价/.test(c.textContent)
      && c.querySelector('.card-price strong').textContent.trim() === '未公布');
    ok(pressUnknown.length === 0, '媒体价机型不会掉进「未公布」那一段', `${pressUnknown.length} 张`);

    let blob = null;
    window.URL.createObjectURL = b => { blob = b; return 'blob:x'; };
    window.URL.revokeObjectURL = () => {};
    doc.getElementById('exportCatalogBtn').click();
    await sleep(400);
    const csv = blob && blob.text ? await blob.text() : '';
    ok(/媒体口径首发价\(元\)/.test(csv), '导出单独列出「媒体口径首发价(元)」列');
    const row = csv.split('\r\n').find(l => l.startsWith('HUAWEI Pura 80,'));
    ok(/,,4699,已通过$/.test(row || ''), '媒体价机型：官方列留空、媒体列写 4699', (row || '').slice(-24));
    dom.window.close();
  }

  /* ================= ⑪ 国补后价只做展示 ================= */
  /* 厂商只公布「国补后价」时，这个数不能当首发价（15%、500 封顶、6000 以上不参与），
     但它是真实信息，所以单独用 subsidyPrice 展示。这里守三条：
     ① 有值就显示「国补后 ¥X」；② 价格位仍是「未公布」，不冒充首发价；
     ③ 不参与排序，也不改变准入（该待审的继续待审）。 */
  console.log('\n⑪ 国补后价（subsidyPrice）');
  {
    const dom = makeDom();
    await sleep(2400);
    const { window } = dom, doc = window.document;
    const P = window.PHONE_DATA || [];
    const withSub = P.filter(p => p.subsidyPrice != null);
    ok(withSub.length >= 3, '存在带国补后价的记录',
      withSub.map(p => `${p.name} ¥${p.subsidyPrice}`).join(' | '));

    /* 夹具：原先固定用 oppo-k15-pro，它本轮已过审（有媒体价）后不再适用。
       改成动态取一台仍待审、且没有可展示价格的机型，临时挂上 subsidyPrice 做展示/排序夹具。 */
    const hp = P.find(x => !window.PhoneEligibility.modelPassed(x)
      && !x.subsidyPrice && (x.priceCN == null || x.priceCN === ''));
    ok(!!hp, '存在可挂国补价夹具的待审机型', hp ? hp.name : '无');
    if (hp) hp.subsidyPrice = 2999;
    ok(!window.PhoneEligibility.modelPassed(hp), '国补后价不影响准入（仍为待审）');

    const input = doc.getElementById('searchInput');
    input.value = hp.name;
    input.dispatchEvent(new window.Event('input', { bubbles: true }));
    await sleep(320);
    const card = [...doc.querySelectorAll('#phoneGrid .phone-card')]
      .find(c => c.querySelector('h3') && c.querySelector('h3').textContent.trim() === hp.name);
    const subLine = card && card.querySelector('.subsidy-line');
    ok(subLine && /国补后\s*¥2,?999/.test(subLine.textContent.replace(/\s+/g, '')), '有国补价就显示「国补后 ¥X」', subLine ? subLine.textContent.trim() : '无');
    const priceStrong = card && card.querySelector('.card-price strong');
    ok(priceStrong && priceStrong.textContent.trim() === '未公布', '价格位仍写「未公布」，不拿国补价冒充首发价', priceStrong ? priceStrong.textContent.trim() : '无');

    /* 排序：把全部展开后按价格升序，带国补价的机器必须落在「未公布」那一段里 */
    input.value = '';
    input.dispatchEvent(new window.Event('input', { bubbles: true }));
    const expand = doc.querySelector('[data-pager="all"]');
    if (expand && !expand.hidden) { expand.click(); await sleep(300); }
    const sel = doc.getElementById('sortSelect');
    sel.value = 'priceAsc';
    sel.dispatchEvent(new window.Event('input', { bubbles: true }));
    await sleep(500);
    const cards = [...doc.querySelectorAll('#phoneGrid .phone-card')];
    const names = cards.map(c => c.querySelector('h3').textContent.trim());
    const texts = cards.map(c => c.querySelector('.card-price strong').textContent.trim());
    const firstUnknown = texts.indexOf('未公布');
    const subIdx = names.indexOf(hp.name);
    ok(subIdx > -1 && firstUnknown > -1 && subIdx >= firstUnknown,
      '国补后价不参与价格排序（落在未公布段）', `国补机位次 ${subIdx} / 首个未公布 ${firstUnknown}`);
    dom.window.close();
  }

  /* ================= ⑫ 页面准入必须与库内标记一致 ================= */
  /* 内联数据为了瘦身会抽走 fieldAudit，只给"还需要它判准入"的记录留一份。
     抽错人不会有任何报错：pressPriceOk / isPressPrice 读不到台账 → 卡片写「未公布」、
     modelPassed 恒 false，而徽标还写着「已核 7/9 · 媒体价」，两句自相矛盾。
     2026-12-14 就出现过一次（只给 auditStatus=verified 留台账，61 台媒体价机型集体掉队）。
     这里不写死机型名，只测"两边数得一样"，数据怎么增删都不会失效。 */
  console.log('\n⑫ 准入一致性（内联台账 vs 库内资格标记）');
  {
    const dom = makeDom();
    await sleep(2400);
    const { window } = dom;
    const P = window.PHONE_DATA || [];
    const press = P.filter(p => p.auditStatus === 'verified_press_price');
    const noLedger = press.filter(p => !Array.isArray(p.fieldAudit) || !p.fieldAudit.length);
    ok(press.length > 0 && noLedger.length === 0, '媒体价机型的内联台账没被构建脚本抽走',
      noLedger.length ? noLedger.map(p => p.id).join(',') : `${press.length} 台齐全`);

    const eligible = P.filter(p => p.eligibleForRanking === true || p.eligibleForRecommendation === true);
    const inPage = P.filter(p => window.PhoneEligibility.modelPassed(p));
    const missing = eligible.filter(p => !window.PhoneEligibility.modelPassed(p));
    ok(eligible.length === inPage.length, '页面准入台数与库内资格标记一致',
      `页面 ${inPage.length} / 库内 ${eligible.length}${missing.length ? ' 缺：' + missing.map(p => p.id).join(',') : ''}`);
    dom.window.close();
  }

  console.log(`\n${pass} 通过 / ${fail} 失败`);
  process.exit(fail ? 1 : 0);
})();
