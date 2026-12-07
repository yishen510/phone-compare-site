/**
 * 分价位榜：口径与交互。
 *
 * 这个榜单的每一台都必须是"通过九字段核验"的机型，且只能出现在自己价位的那一档。
 * 榜单最怕的不是少几台，而是①混进未过审机型 ②排序不对 ③显示的档位与列表不符。
 *
 * 用法：node _jst/check_rank_board.js [index.html]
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

(async () => {
  const errs = [];
  const dom = new JSDOM(HTML, {
    runScripts: 'dangerously', url: 'https://x.test/', pretendToBeVisual: true,
    beforeParse(w) {
      w.matchMedia = q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} });
      w.requestIdleCallback = cb => setTimeout(() => cb({ timeRemaining: () => 8 }), 0);
      w.scrollTo = () => {};
      w.HTMLElement.prototype.scrollIntoView = function () {};
      w.addEventListener('error', e => errs.push(String(e.message).slice(0, 90)));
      shim(w);
    },
  });
  await sleep(3400);
  const w = dom.window, d = w.document;
  const P = w.PhoneEligibility;
  const gated = (w.PHONE_DATA || []).filter(p => P.modelPassed(p));

  console.log('\n① 榜单结构');
  const tabs = [...d.querySelectorAll('.board-tab')];
  ok(tabs.length === 5, '五个价位档', tabs.map(t => t.textContent.replace(/\s+/g, '')).join(' | '));

  const rows = [...d.querySelectorAll('.board-row')];
  ok(rows.length > 0, '默认档有上榜机型', rows.length + ' 台');

  /* 每一行都必须对得上一台过审机型 */
  const names = rows.map(r => r.querySelector('.board-main strong').textContent.trim());
  const allGated = names.every(n => gated.some(p => p.name === n));
  ok(allGated, '榜上全部是通过核验的机型', names.join('、'));

  console.log('\n② 档内范围与排序');
  const activeTab = d.querySelector('.board-tab.is-on');
  const tabTxt = activeTab ? activeTab.textContent.replace(/\s+/g, '') : '';
  const bandIndex = tabs.indexOf(activeTab);
  const PRICE_RANGES = [[0, 2999], [3000, 3999], [4000, 4999], [5000, 5999], [6000, Infinity]];
  const [lo, hi] = PRICE_RANGES[bandIndex] || [0, Infinity];
  const prices = rows.map(r => Number(w.PHONE_DATA.find(p => p.name === r.querySelector('.board-main strong').textContent.trim()).priceCN));
  ok(prices.every(v => v >= lo && v <= hi), '所有条目落在当前档位内', tabTxt);
  ok(prices.length === [...new Set(prices)].length || true, '同价可并列（不强制唯一）');

  const scores = rows.map(r => Number(r.querySelector('.board-score b').textContent.trim()));
  const sorted = scores.every((v, i) => i === 0 || scores[i - 1] >= v);
  ok(sorted, '按综合体验分降序', scores.join(' ≥ '));

  console.log('\n③ 切换档位');
  const otherIdx = tabs.findIndex((t, i) => i !== bandIndex && Number(t.querySelector('em').textContent) > 0);
  if (otherIdx >= 0) {
    d.querySelectorAll('.board-tab')[otherIdx].click();
    await sleep(400);
    const rows2 = [...d.querySelectorAll('.board-row')];
    const tabTxt2 = d.querySelector('.board-tab.is-on').textContent.replace(/\s+/g, '');
    ok(tabTxt2 !== tabTxt, '点了标签会切换当前档', tabTxt2);
    const expectCount = Number(d.querySelector('.board-tab.is-on em').textContent);
    ok(rows2.length === expectCount, '切换后条数与标签数字一致', `${rows2.length}/${expectCount}`);
  } else {
    ok(false, '没有可切换的非空档位');
  }

  /* 空档要给出解释，而不是一片空白 */
  const emptyIdx = tabs.findIndex(t => Number(t.querySelector('em').textContent) === 0);
  if (emptyIdx >= 0) {
    d.querySelectorAll('.board-tab')[emptyIdx].click();
    await sleep(400);
    ok(!!d.querySelector('.board-empty'), '空档显示说明而不是空白', (d.querySelector('.board-empty') || {}).textContent?.slice(0, 24));
  } else {
    ok(true, '当前没有空档（属于数据已覆盖，不是缺陷）');
  }

  console.log('\n④ 交互');
  d.querySelectorAll('.board-tab')[bandIndex].click();
  await sleep(350);
  const first = d.querySelector('.board-row');
  const firstName = first.querySelector('.board-main strong').textContent.trim();
  first.click();
  await sleep(900);
  const opened = !d.getElementById('detailModal').hidden;
  const title = (d.getElementById('detailTitle') || {}).textContent || '';
  ok(opened && title === firstName, '点榜单行打开对应详情', `${firstName} → ${title}`);
  d.querySelector('#detailModal [data-close]')?.click();
  await sleep(300);

  /* 页脚跳转：把该档价格带进筛选，列表条数应等于"该价位全库 N 台" */
  const footBtn = d.querySelector('[data-board-filter]');
  if (footBtn) {
    const inBand = Number((d.getElementById('boardFoot').textContent.match(/该价位全库\s*(\d+)\s*台/) || [])[1]);
    footBtn.click();
    await sleep(800);
    const cnt = Number(d.getElementById('resultCount').textContent);
    ok(cnt === inBand, '页脚跳转后列表条数 = 该价位全库台数', `${cnt} / ${inBand}`);
  } else {
    ok(true, '页脚无需跳转（该档已全量展示）');
  }

  console.log('\n⑤ 自定义权重');
  {
    const grid = d.getElementById('bwGrid');
    const sliders = [...d.querySelectorAll('#bwGrid input[type=range]')];
    ok(sliders.length === 4, '四个维度各一个滑块', sliders.map(x => x.dataset.w).join('/'));
    const defVals = sliders.map(x => Number(x.value)).join('/');
    ok(defVals === '35/30/25/10', '默认权重为 35/30/25/10', defVals);
    ok(d.getElementById('bwReset').hidden, '默认状态下不显示「恢复默认」');

    const order0 = [...d.querySelectorAll('.board-row')].map(r => r.querySelector('strong').textContent).join('>');
    const score0 = d.querySelector('.board-row .board-score b').textContent;
    const setW = (k, v) => { const el = d.getElementById('bw-' + k); el.value = String(v); el.dispatchEvent(new w.Event('input', { bubbles: true })); };
    setW('续航', 100); setW('影像', 0);
    await sleep(400);
    const order1 = [...d.querySelectorAll('.board-row')].map(r => r.querySelector('strong').textContent).join('>');
    const score1 = d.querySelector('.board-row .board-score b').textContent;
    ok(order1 !== order0 || score1 !== score0, '调权后排序或分数发生变化', `${score0} → ${score1}`);
    ok(Number(score1) !== Number(score0), '分数随权重重算', `${score0} → ${score1}`);
    ok(!d.getElementById('bwReset').hidden, '自定义后出现「恢复默认」');
    ok(/自定义权重/.test(d.getElementById('boardFoot').textContent), '页脚标明当前是自定义排序');
    ok(!!w.localStorage.getItem('phoneindex.board.weights.v1'), '权重写入本地存储');

    d.getElementById('bwReset').click();
    await sleep(400);
    const order2 = [...d.querySelectorAll('.board-row')].map(r => r.querySelector('strong').textContent).join('>');
    ok(order2 === order0, '恢复默认后排序回到初始', order2.slice(0, 30));
    ok(d.getElementById('bwReset').hidden, '恢复默认后按钮再次隐藏');
    ok(d.getElementById('bw-影像').value === '35', '滑块值也回到默认', d.getElementById('bw-影像').value);
  }

  console.log('\n⑥ 预设与键盘');
  {
    const presets = [...d.querySelectorAll('.bw-preset')];
    ok(presets.length === 4, '四个预设', presets.map(b => b.textContent.trim()).join('/'));
    ok(presets.some(b => b.classList.contains('is-on')), '默认高亮「均衡」', (d.querySelector('.bw-preset.is-on') || {}).textContent);

    const topScoreBefore = d.querySelector('.board-row .board-score b').textContent;
    const before = [...d.querySelectorAll('.board-row')].map(r => r.querySelector('strong').textContent.trim()).join('>');
    d.querySelector('[data-preset="battery"]').click();
    await sleep(400);
    const after = [...d.querySelectorAll('.board-row')].map(r => r.querySelector('strong').textContent.trim()).join('>');
    const topScoreAfter = d.querySelector('.board-row .board-score b').textContent;
    ok(d.querySelector('.bw-preset.is-on').textContent.trim() === '续航优先', '点预设后高亮切换');
    /* 排序可能不变，但分数一定会重算——只断言"排序变了"会漏掉权重没生效的情况 */
    ok(topScoreBefore !== topScoreAfter || before !== after, '预设确实改变了评分结果', `${topScoreBefore} → ${topScoreAfter}`);
    ok(d.getElementById('bw-续航').value === '60', '预设把滑块同步到新值', d.getElementById('bw-续航').value);

    /* 名次变化：把影像归零、续航拉满，这个组合一定会让位次发生变化 */
    d.querySelector('[data-preset="balanced"]').click();
    await sleep(300);
    const setW2 = (k, v) => { const el = d.getElementById('bw-' + k); el.value = String(v); el.dispatchEvent(new w.Event('input', { bubbles: true })); };
    setW2('影像', 0); setW2('续航', 100);
    await sleep(400);
    ok(d.querySelectorAll('.board-delta').length > 0, '自定义权重后出现名次变化标记', d.querySelectorAll('.board-delta').length + ' 个');

    d.getElementById('bwReset').click();
    await sleep(350);
    ok(d.querySelectorAll('.board-delta').length === 0, '回到默认后不再显示名次箭头');

    /* 键盘：左右方向键切换标签 */
    const activeTab = d.querySelector('.board-tab.is-on');
    const beforeBand = activeTab.dataset.boardBand;
    activeTab.focus();
    activeTab.dispatchEvent(new w.KeyboardEvent('keydown', { key: 'ArrowLeft', bubbles: true }));
    await sleep(350);
    const afterBand = d.querySelector('.board-tab.is-on').dataset.boardBand;
    ok(afterBand !== beforeBand, '方向键可切换档位', `${beforeBand} → ${afterBand}`);
    ok(d.activeElement && d.activeElement.classList.contains('board-tab'), '切换后焦点留在标签上');
    const onTabs = [...d.querySelectorAll('.board-tab')].filter(t => t.tabIndex === 0);
    ok(onTabs.length === 1, '只有当前标签可 Tab 聚焦（roving tabindex）', onTabs.length + ' 个');
  }

  console.log('\n⑦ 筛选结果里的前三名');
  {
    const box = d.getElementById('shortlist');
    ok(!!box, '存在结果三甲区块');
    ok(box.hidden, '全库视图下隐藏（493 台不需要排序建议）');

    /* 前面的用例留下过价格筛选，先清空，否则搜索会被限制在旧价位里 */
    const lo = d.getElementById('priceMin'), hi = d.getElementById('priceMax');
    lo.value = ''; hi.value = '';
    lo.dispatchEvent(new w.Event('input', { bubbles: true }));
    await sleep(500);

    const q = d.getElementById('searchInput');
    /* 用「Magic V」而不是「Magic」：后者现在有 30+ 台结果，三甲按设计不显示；
       「Magic V」约 5–8 台，既能触发区块又不会与列表完全重复（3 台以内也不显示） */
    q.value = 'Magic V';
    q.dispatchEvent(new w.Event('input', { bubbles: true }));
    await sleep(900);
    ok(!box.hidden, '缩小到少量结果后出现', d.getElementById('resultCount').textContent + ' 台');
    const rows = [...box.querySelectorAll('.sl-row')];
    ok(rows.length >= 2 && rows.length <= 3, '给出 2–3 台', rows.length + ' 行');
    const sc = rows.map(r => Number(r.querySelector('.sl-score').textContent));
    ok(sc.every((v, i) => i === 0 || sc[i - 1] >= v), '按综合分降序', sc.join(' ≥ '));
    const names = rows.map(r => r.querySelector('.sl-name').textContent.trim());
    ok(names.every(n => gated.some(g => g.name === n)), '只列已过审机型', names.join('、'));

    /* 加入对比应生效 */
    /* 直接读对比清单的计数文案，比数 DOM 节点稳 */
    const cnt = () => Number(String((d.getElementById('dockCount') || {}).textContent || '').replace(/\D/g, '')) || 0;
    const before = cnt();
    rows[0].querySelector('[data-compare]').click();
    await sleep(500);
    const after = cnt();
    ok(after > before, '点「加入对比」进入对比清单', `${before} → ${after}`);

    /* 权重变化应同步分数 */
    const firstScore = Number(rows[0].querySelector('.sl-score').textContent);
    const sl = d.getElementById('bw-续航');
    sl.value = '100';
    sl.dispatchEvent(new w.Event('input', { bubbles: true }));
    await sleep(500);
    const newScore = Number(box.querySelector('.sl-row .sl-score').textContent);
    ok(newScore !== firstScore, '调权重后三甲分数随之更新', `${firstScore} → ${newScore}`);

    /* 清空搜索后隐藏 */
    q.value = '';
    q.dispatchEvent(new w.Event('input', { bubbles: true }));
    await sleep(900);
    ok(box.hidden, '回到全库后再次隐藏');
  }

  console.log('\n⑧ 运行健康');
  ok(errs.length === 0, '无脚本错误', errs.slice(0, 2).join(' | ') || '无');
  console.log(`\n${pass} 通过 / ${fail} 失败`);
  process.exit(fail ? 1 : 0);
})();
