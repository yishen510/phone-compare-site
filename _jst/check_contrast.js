/**
 * 对比度体检：按 WCAG 2.1 的 1.4.3 逐元素算对比度。
 *
 * 为什么不用现成工具：站点大量用 rgba 表面叠在深色底上，
 * 直接拿 computedStyle 的 color/background 比会得到假阳性；
 * 必须按祖先链把 alpha 逐层合成，再算相对亮度。
 *
 * 判定阈值：正文 4.5:1，大字号（≥24px，或 ≥18.66px 且 700 以上）3:1。
 * 背景是渐变的元素不做判定（合影合成不可靠），单独计数报告。
 *
 * 用法：node _jst/check_contrast.js [url] [width]
 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL_ = process.argv[2] || 'https://yishen510.github.io/phone-compare-site/';
const WIDTH = Number(process.argv[3] || 1280);
const SCHEME = process.argv[4] || 'light';
const PORT = 9750 + Math.floor(Math.random() * 40);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'ct-'));
const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-sync', '--disable-extensions', `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const get = u => new Promise((res, rej) => {
  http.get(u, r => { let b = ''; r.on('data', d => b += d); r.on('end', () => { try { res(JSON.parse(b)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  await sleep(2000);
  const list = await get(`http://127.0.0.1:${PORT}/json/list`);
  const page = list.find(t => t.type === 'page' && /about:blank/.test(t.url)) || list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise(r => ws.on('open', r));
  let seq = 0;
  const call = (m, p) => new Promise(res => {
    const id = ++seq;
    const on = raw => { const x = JSON.parse(raw); if (x.id === id) { ws.off('message', on); res(x.result); } };
    ws.on('message', on); ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  });

  await call('Page.enable');
  await call('Runtime.enable');
  await call('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: 900, deviceScaleFactor: 1, mobile: false });
  /* 直接以目标主题加载：先写 localStorage 再导航。
     之前用"点按钮切换"测，结果里混进一批仍然 resolve 到旧主题变量的节点
     （同一元素在独立探针里颜色是对的），换成加载即目标主题，排除这条干扰。 */
  await call('Page.addScriptToEvaluateOnNewDocument', {
    source: `try{localStorage.setItem('phoneindex.theme.v1','${SCHEME}')}catch(e){}`,
  });
  await call('Page.navigate', { url: URL_ });
  for (let i = 0; i < 25; i++) {
    await sleep(500);
    const n = await call('Runtime.evaluate', { expression: `document.querySelectorAll('#phoneGrid .phone-card').length`, returnByValue: true });
    if (n.result.value > 0) break;
  }
  await sleep(1200);

  const expr = `
  (() => {
    const parse = c => {
      const m = String(c).match(/rgba?\\(([^)]+)\\)/);
      if (!m) return null;
      const p = m[1].split(',').map(Number);
      return [p[0], p[1], p[2], p[3] === undefined ? 1 : p[3]];
    };
    const over = (fg, bg) => {
      const a = fg[3];
      return [Math.round(fg[0]*a+bg[0]*(1-a)), Math.round(fg[1]*a+bg[1]*(1-a)), Math.round(fg[2]*a+bg[2]*(1-a)), 1];
    };
    const lin = v => { v /= 255; return v <= 0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); };
    const L = c => 0.2126*lin(c[0]) + 0.7152*lin(c[1]) + 0.0722*lin(c[2]);
    const ratio = (a, b) => { const l1 = L(a), l2 = L(b); return (Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05); };

    const bgInfo = el => {
      const stack = []; let img = false;
      for (let n = el; n; n = n.parentElement) {
        const cs = getComputedStyle(n);
        if (cs.backgroundImage && cs.backgroundImage !== 'none') img = true;
        const c = parse(cs.backgroundColor);
        if (c && c[3] > 0) stack.push(c);
      }
      let base = [255,255,255,1];
      const html = parse(getComputedStyle(document.documentElement).backgroundColor);
      if (html && html[3] === 1) base = html;
      for (let i = stack.length-1; i >= 0; i--) base = over(stack[i], base);
      return { color: base, img };
    };

    const out = [];
    let checked = 0, skippedGradient = 0;
    const all = document.querySelectorAll('body *');
    for (const el of all) {
      /* 只测有直接文本的元素，父容器会重复统计 */
      const direct = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length >= 1);
      if (!direct) continue;
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height) continue;
      const cs = getComputedStyle(el);
      if (cs.visibility === 'hidden' || cs.display === 'none' || Number(cs.opacity) === 0) continue;
      const fg0 = parse(cs.color);
      if (!fg0) continue;
      const bg = bgInfo(el);
      if (bg.img) { skippedGradient++; continue; }
      const fg = fg0[3] < 1 ? over(fg0, bg.color) : fg0;
      const cr = ratio(fg, bg.color);
      const px = parseFloat(cs.fontSize) || 16;
      const bold = (Number(cs.fontWeight) || 400) >= 700;
      const large = px >= 24 || (px >= 18.66 && bold);
      const need = large ? 3 : 4.5;
      checked++;
      if (cr + 0.01 < need) {
        const cls = (el.className || '').toString().split(' ').filter(Boolean)[0] || '';
        let host = el; while (host && !host.id) host = host.parentElement;
        out.push({
          sel: el.tagName.toLowerCase() + (cls ? '.' + cls : ''),
          host: host ? host.id : '(no-id)',
          raw: getComputedStyle(el).color,
          html: el.outerHTML.slice(0, 130),
          text: (el.textContent || '').trim().slice(0, 22),
          cr: Math.round(cr * 100) / 100,
          need,
          px: Math.round(px * 10) / 10,
          fg: 'rgb(' + fg.slice(0,3).join(',') + ')',
          bg: 'rgb(' + bg.color.slice(0,3).join(',') + ')'
        });
      }
    }
    out.sort((a,b) => a.cr - b.cr);
    return JSON.stringify({ checked, skippedGradient, total: out.length, worst: out.slice(0, 14) });
  })()
  `;
  const theme = await call('Runtime.evaluate', { expression: `document.documentElement.getAttribute('data-theme')`, returnByValue: true });
  /* 量两遍取交集：主题切换后网格可能还在分批重绘，单次采样会抓到
     刚插入、尚未套用新变量的节点（表现为"深字压深底"的假阳性）。 */
  const r1 = await call('Runtime.evaluate', { expression: expr, returnByValue: true });
  await sleep(600);
  const r2 = await call('Runtime.evaluate', { expression: expr, returnByValue: true });
  const d1 = JSON.parse(r1.result.value), d2 = JSON.parse(r2.result.value);
  const stable = new Set(d2.worst.map(x => x.sel + '|' + x.text + '|' + x.cr));
  const d = {
    checked: d2.checked,
    skippedGradient: d2.skippedGradient,
    total: d2.total,
    worst: d1.worst.filter(x => stable.has(x.sel + '|' + x.text + '|' + x.cr)),
  };

  console.log(`\n测量宽度 ${WIDTH}px · 期望 ${SCHEME}，实际 data-theme=${theme.result.value}`);
  console.log(`参与判定 ${d.checked} 个文本元素；因渐变背景跳过 ${d.skippedGradient} 个`);
  console.log(`不达标 ${d.total} 个\n`);
  d.worst.forEach(x => {
    console.log(`  ${String(x.cr).padStart(5)}:1 (需 ${x.need})  ${x.px}px  ${x.sel} @${x.host}  「${x.text}」  ${x.raw} → ${x.fg} on ${x.bg}\n        ${x.html}`);
  });
  if (!d.total) console.log('  全部达标');

  ws.close(); child.kill();
  process.exit(d.total ? 1 : 0);
})().catch(e => { console.log('探针异常', e && e.message); child.kill(); process.exit(1); });
