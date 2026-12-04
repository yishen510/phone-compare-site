/* 把 JS 渲染页面的可见文本落盘，供审计脚本核对原文。
   用法：node _jst/dump_rendered.js <url> <out.txt> [waitMs]
   为什么需要：荣耀等厂商规格页的数值由前端注入，curl 只能拿到标签壳，
   审计要"引用页面原文"，就必须先真实渲染一次。 */
const { spawn } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path'), http = require('http');
const WebSocket = require('ws');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const [URL_, OUT, WAIT] = process.argv.slice(2);
const waitMs = Number(WAIT || 8000);
const PORT = 8800 + Math.floor(Math.random() * 60);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'dump-'));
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
  await call("Runtime.evaluate",{expression:"window.scrollTo(0, document.body.scrollHeight)"});
  await sleep(2500);
  await call("Runtime.evaluate",{expression:"window.scrollTo(0, 0)"});
  await sleep(800);
  const r = await call('Runtime.evaluate',{expression:`document.body.innerText||''`,returnByValue:true});
  const text = (r.result && r.result.value) || '';
  fs.writeFileSync(OUT, text, 'utf8');
  console.log(`dumped ${text.length} chars → ${OUT}`);
  ws.close(); child.kill(); process.exit(0);
})().catch(e=>{console.log('ERR', e && e.message); child.kill(); process.exit(1);});
