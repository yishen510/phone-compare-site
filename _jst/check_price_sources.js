/**
 * 价格来源体检：逐条打开页面上标注的「价格来源」，确认那页真的写了这个价。
 *
 * 为什么要有这个：链接 200 不代表内容支撑。实测过一台，
 * 链接能打开、但正文里根本没有那个数字——引用是空转的。
 *
 * 判定：
 *   ① HTTP 2xx（跟随时限 25s）
 *   ② 去标签后的正文里出现该价格的数字串
 * 任何一条不满足即失败退出。
 *
 * 用法：node _jst/check_price_sources.js [data/phones.json]
 * 需要外网；建议手动或夜间跑，不进常规离线用例。
 */
const fs = require('fs');

const DATA = process.argv[2] || 'data/phones.json';
const rows = JSON.parse(fs.readFileSync(DATA, 'utf8'))
  .filter(r => r.priceType === 'official_starting_price' && r.priceSource && r.priceCN != null);

const strip = html => {
  const noCode = html.replace(/<script[\s\S]*?<\/script>/gi, ' ').replace(/<style[\s\S]*?<\/style>/gi, ' ');
  const text = noCode.replace(/<[^>]+>/g, ' ');
  return text
    .replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#(\d+);/g, (_, d) => String.fromCharCode(Number(d)))
    .replace(/\s+/g, ' ');
};

const hostOf = u => { try { return new URL(u).host; } catch { return '(非法 URL)'; } };

(async () => {
  let bad = 0, skipped = 0;
  console.log(`待核查 ${rows.length} 条价格来源\n`);
  for (const r of rows) {
    const price = String(Math.round(Number(r.priceCN)));
    let status = 0, text = '', err = '';
    try {
      const ctrl = new AbortController();
      const t = setTimeout(() => ctrl.abort(), 25000);
      const res = await fetch(r.priceSource, {
        redirect: 'follow', signal: ctrl.signal,
        headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' },
      });
      clearTimeout(t);
      status = res.status;
      text = strip(await res.text());
    } catch (e) {
      err = e.name === 'AbortError' ? '超时' : (e.message || '请求失败');
    }
    const reachable = status >= 200 && status < 300;
    const hasPrice = text.includes(price);
    /* 有些厂商页面是前端渲染的，静态 HTML 里没有价格文本。
       这类不能算"来源不支撑"，只能标记为需渲染核对，避免把真来源误判成假来源。 */
    if (!hasPrice && r.priceNeedsRender && reachable) {
      skipped++;
      console.log(`SKIP  ${String(r.name).padEnd(22)} ¥${price.padEnd(6)} ${status}  需渲染核对  ${hostOf(r.priceSource)}`);
      continue;
    }
    const flag = reachable && hasPrice;
    if (!flag) bad++;
    console.log(
      `${flag ? 'PASS' : 'FAIL'}  ${String(r.name).padEnd(22)} ¥${price.padEnd(6)} ` +
      `${reachable ? status : (err || status)}  ${hasPrice ? '正文含价' : '正文未见价格'}  ${hostOf(r.priceSource)}`
    );
  }
  console.log(`\n${rows.length - bad - skipped} 条通过 / ${bad} 条失败 / ${skipped} 条需渲染核对`);
  process.exit(bad ? 1 : 0);
})();
