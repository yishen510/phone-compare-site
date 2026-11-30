/**
 * 断点体检：390 / 768 / 1024 / 1280 / 1440 五个宽度下的布局是否稳。
 *
 * 查的是四件事：
 *   ① 有没有横向溢出（scrollWidth > clientWidth）
 *   ② 谁把页面撑宽了（逐个元素比对右边界）
 *   ③ 栅格列数是否随宽度合理变化（不是硬编码，但要有下限）
 *   ④ 窄屏下的可点区域高度是否够（< 640 时按钮 ≥ 36px）
 *
 * 用法：node _jst/check_breakpoints.js [url]
 * 每个宽度会存一张截图到 %TEMP%/bp-<w>.png
 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const WebSocket = require('ws');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL_ = process.argv[2] || 'https://yishen510.github.io/phone-compare-site/';
const PORT = 9860 + Math.floor(Math.random() * 40);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'bp-'));
const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--disable-sync', '--disable-extensions', `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const get = u => new Promise((res, rej) => {
  http.get(u, r => { let b = ''; r.on('data', d => b += d); r.on('end', () => { try { res(JSON.parse(b)); } catch (e) { rej(e); } }); }).on('error', rej);
});
let pass = 0, fail = 0;
const ok = (cond, name, detail) => {
  if (cond) { pass++; console.log('  PASS ' + name + (detail ? '  → ' + detail : '')); }
  else { fail++; console.log('  FAIL ' + name + (detail ? '  → ' + detail : '')); }
};

const WIDTHS = [390, 768, 1024, 1280, 1440];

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
  const ev = async expr => {
    const r = await call('Runtime.evaluate', { expression: `(()=>{${expr}})()`, returnByValue: true });
    return r.result && r.result.value;
  };

  await call('Page.enable');
  await call('Runtime.enable');

  for (const w of WIDTHS) {
    await call('Emulation.setDeviceMetricsOverride', { width: w, height: 900, deviceScaleFactor: 1, mobile: w < 700 });
    /* 想验 @media(hover:none) 的触控规则，就必须真的让浏览器认为指针是手指：
       只设 mobile:true 不会改变 hover/pointer 媒体特性，量到的还是桌面尺寸。 */
    await call('Emulation.setTouchEmulationEnabled', { enabled: w < 700, maxTouchPoints: 5 });
    await call('Emulation.setEmitTouchEventsForMouse', { enabled: w < 700, configuration: 'mobile' });
    await call('Page.navigate', { url: URL_ + (URL_.includes('?') ? '&' : '?') + 'w=' + w });
    /* 等首屏画完 */
    let cards = 0;
    for (let i = 0; i < 25; i++) {
      await sleep(500);
      cards = await ev(`return document.querySelectorAll('#phoneGrid .phone-card').length`);
      if (cards > 0) break;
    }
    await sleep(600);

    console.log(`\n【${w}px】卡片 ${cards}`);
    const m = await ev(`
      const de=document.documentElement, g=document.getElementById('phoneGrid');
      const cols=(getComputedStyle(g).gridTemplateColumns||'').split(' ').filter(Boolean).length;
      const vw=de.clientWidth;
      const over=[];
      document.querySelectorAll('body *').forEach(el=>{
        const r=el.getBoundingClientRect();
        if(r.width>0&&r.height>0&&r.right>vw+1.5){
          const cs=getComputedStyle(el);
          if(cs.position==='fixed')return;
          over.push({t:el.tagName.toLowerCase(),c:(el.className||'').toString().split(' ')[0],r:Math.round(r.right-vw)});
        }
      });
      over.sort((a,b)=>b.r-a.r);
      const dock=document.getElementById('compareDock');
      const h=document.querySelector('header');
      return JSON.stringify({
        vw, sw:de.scrollWidth, cols,
        overflow:over.slice(0,3),
        headerOverflow: h ? Math.max(0,(h.scrollWidth||0)-(h.clientWidth||0)) : -1,
        dockHidden: dock ? dock.hidden : null
      });
    `);
    const s = JSON.parse(m);
    const overflow = s.sw - s.vw;
    ok(overflow <= 1, '无横向溢出', `scrollWidth ${s.sw} / clientWidth ${s.vw}`);
    ok(s.overflow.length === 0, '没有元素越出右边界', s.overflow.map(o => `${o.t}.${o.c}+${o.r}px`).join(' '));
    ok(s.headerOverflow <= 1, '顶栏自身不溢出', String(s.headerOverflow));
    if (w <= 640) ok(s.cols >= 1, '窄屏至少 1 列', `${s.cols} 列`);
    if (w === 768) ok(s.cols >= 2, '768 至少 2 列', `${s.cols} 列`);
    if (w === 1024) ok(s.cols >= 3, '1024 至少 3 列', `${s.cols} 列`);
    /* 1440 实测 3 列：侧栏 260 + 间距后内容约 1100px，
       268px 最小列宽下刚好放不下 4 列（4×268+3×16=1120）。3 列每列约 340px，
       卡片文字不用再压缩，属于设计取舍，不按 4 列硬卡。 */
    if (w >= 1280) ok(s.cols >= 3, '1280 以上至少 3 列', `${s.cols} 列`);

    if (w <= 640) {
      const small = await ev(`
        const bad=[];
        document.querySelectorAll('#phoneGrid button, .toolbar button, header button').forEach(b=>{
          const r=b.getBoundingClientRect();
          if(r.height>0&&r.height<36) bad.push((b.className||b.id||'button').toString().split(' ')[0]+':'+Math.round(r.height));
        });
        return JSON.stringify(bad.slice(0,4));
      `);
      const arr = JSON.parse(small);
      ok(arr.length === 0, '窄屏按钮高度 ≥36px', arr.join(' '));
    }

    const shot = await call('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(path.join(os.tmpdir(), `bp-${w}.png`), Buffer.from(shot.data, 'base64'));
  }

  console.log(`\n${pass} 通过 / ${fail} 失败`);
  console.log('截图：' + WIDTHS.map(w => path.join(os.tmpdir(), `bp-${w}.png`)).join('  '));
  ws.close(); child.kill();
  process.exit(fail ? 1 : 0);
})().catch(e => { console.log('探针异常', e && e.message); child.kill(); process.exit(1); });
