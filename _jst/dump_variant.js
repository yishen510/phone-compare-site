/* 渲染「带版本切换的厂商参数页」，并先点掉指定版本页签再落盘文本。
   用法：node _jst/dump_variant.js <url> <out.txt> <tabText> [waitMs]
   起因：vivo / iQOO 的 /vivo/param/<slug> 一页里用页签挂多个版本
   （如「iQOO Z9 Turbo / iQOO Z9 Turbo 长续航版 / Z9 Turbo+ / Z9 / Z9x」），
   默认只渲染第一个版本；不点页签就拿不到目标版本的「建议零售价」。 */
const { spawn } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path'), http = require('http');
const WebSocket = require('ws');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const [URL_, OUT, TAB, WAIT] = process.argv.slice(2);
const waitMs = Number(WAIT || 9000);
const PORT = 8900 + Math.floor(Math.random() * 60);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'dumpv-'));
const child = spawn(EDGE, ['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',
  '--disable-sync','--disable-extensions',`--remote-debugging-port=${PORT}`,`--user-data-dir=${prof}`,'about:blank'],{stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
const get = u => new Promise((res,rej)=>{http.get(u,r=>{let b='';r.on('data',d=>b+=d);r.on('end',()=>{try{res(JSON.parse(b))}catch(e){rej(e)}})}).on('error',rej)});
(async()=>{
  await sleep(2200);
  const list = await get(`http://127.0.0.1:${PORT}/json/list`);
  const page = list.find(t=>t.type==='page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise(r=>ws.on('open',r));
  let seq=0;
  const call=(m,p)=>new Promise(res=>{const id=++seq;const on=raw=>{const x=JSON.parse(raw);if(x.id===id){ws.off('message',on);res(x.result)}};ws.on('message',on);ws.send(JSON.stringify({id,method:m,params:p||{}}))});
  await call('Page.enable'); await call('Runtime.enable');
  await call('Emulation.setDeviceMetricsOverride',{width:1366,height:900,deviceScaleFactor:1,mobile:false});
  await call('Page.navigate',{url:URL_});
  await sleep(waitMs);

  /* 支持连续点多个页签：TAB 用 | 分隔，例如 "iQOO Z9 Turbo 长续航版|规格参数"。
     先把产品切到目标版本，再切到「规格参数」页签 —— 建议零售价只在规格参数里。 */
  for (const want of String(TAB).split('|').map(x => x.trim()).filter(Boolean)) {
    const tabExpr = `(() => {
      const want = ${JSON.stringify(want)};
      const cands = [...document.querySelectorAll('a,li,div,span,button')]
        .filter(el => el.childElementCount === 0 && el.textContent.trim() === want);
      if (!cands.length) return JSON.stringify({ok:false, seen:[...new Set([...document.querySelectorAll('a,li')]
        .map(e=>e.textContent.trim()).filter(t=>t && t.length<24).slice(0,40))]});
      cands[0].click();
      return JSON.stringify({ok:true});
    })()`;
    const t = await call('Runtime.evaluate',{expression:tabExpr,returnByValue:true});
    console.log('tab:', want, '→', t.result && t.result.value);
    await sleep(3200);
  }
  await call("Runtime.evaluate",{expression:"window.scrollTo(0, document.body.scrollHeight)"});
  await sleep(2000);
  await call("Runtime.evaluate",{expression:"window.scrollTo(0, 0)"});
  await sleep(600);
  const r = await call('Runtime.evaluate',{expression:`document.body.innerText||''`,returnByValue:true});
  const text = (r.result && r.result.value) || '';
  fs.writeFileSync(OUT, text, 'utf8');
  console.log(`dumped ${text.length} chars → ${OUT}`);
  ws.close(); child.kill(); process.exit(0);
})().catch(e=>{console.log('ERR', e && e.message); child.kill(); process.exit(1);});
