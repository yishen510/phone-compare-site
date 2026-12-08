const { spawn } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path'), http = require('http');
const WebSocket = require('ws');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const URL_ = process.argv[2];
const PORT = 9820 + Math.floor(Math.random() * 40);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'pm-'));
spawn(EDGE, ['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',
 '--disable-sync','--disable-extensions',`--remote-debugging-port=${PORT}`,`--user-data-dir=${prof}`,'about:blank'],{stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
const get = u => new Promise((res,rej)=>{http.get(u,r=>{let b='';r.on('data',d=>b+=d);r.on('end',()=>{try{res(JSON.parse(b))}catch(e){rej(e)}})}).on('error',rej)});
(async()=>{
 await sleep(2000);
 const list = await get(`http://127.0.0.1:${PORT}/json/list`);
 const ws = new WebSocket(list.find(t=>t.type==='page').webSocketDebuggerUrl);
 await new Promise(r=>ws.on('open',r));
 let seq=0;
 const call=(m,p)=>new Promise(res=>{const id=++seq;const on=raw=>{const x=JSON.parse(raw);if(x.id===id){ws.off('message',on);res(x.result)}};ws.on('message',on);ws.send(JSON.stringify({id,method:m,params:p||{}}))});
 const ev=async e=>{const r=await call('Runtime.evaluate',{expression:`(()=>{${e}})()`,returnByValue:true});return r.result&&r.result.value};
 await call('Page.enable');await call('Runtime.enable');
 for (const w of [360,390,414,480,600,768,1024]) {
  await call('Emulation.setDeviceMetricsOverride',{width:w,height:900,deviceScaleFactor:1,mobile:w<700});
  await call('Emulation.setTouchEmulationEnabled',{enabled:w<700,maxTouchPoints:5});
  await call('Page.navigate',{url:URL_});
  for(let i=0;i<25;i++){await sleep(400);const c=await ev('return document.querySelectorAll("#phoneGrid .phone-card").length');if(c>0)break;}
  await sleep(700);
  const r = await ev(`
   const vw=document.documentElement.clientWidth, de=document.documentElement;
   const g=document.getElementById('phoneGrid');
   const cols=getComputedStyle(g).gridTemplateColumns.split(' ').filter(Boolean).length;
   const bad=[];
   document.querySelectorAll('body *').forEach(el=>{const b=el.getBoundingClientRect();if(b.width>0&&b.height>0&&b.right>vw+1.5&&getComputedStyle(el).position!=='fixed')bad.push(el.tagName.toLowerCase()+'.'+(el.className||'').toString().split(' ')[0]+'+'+Math.round(b.right-vw));});
   const c=document.querySelector('#phoneGrid .phone-card');
   return JSON.stringify({vw,sw:de.scrollWidth,cols,bad:bad.slice(0,4),cardW:Math.round(c.getBoundingClientRect().width),topH:Math.round(c.querySelector('.card-top').getBoundingClientRect().height)});
  `);
  console.log(w+'px → '+r);
 }
 // 截图：390 卡片区 + 对比栏
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:true});
 await call('Page.navigate',{url:URL_});
 for(let i=0;i<25;i++){await sleep(400);const c=await ev('return document.querySelectorAll("#phoneGrid .phone-card").length');if(c>0)break;}
 await sleep(900);
 // 选中两台触发对比栏
 await ev(`const bs=[...document.querySelectorAll('#phoneGrid [data-compare]')].slice(0,2);bs.forEach(b=>b.click());return 1`);
 await sleep(500);
 await ev(`window.scrollTo(0, document.querySelector('#phoneGrid').getBoundingClientRect().top+window.scrollY-70);return 1`);
 await sleep(600);
 const shot=await call('Page.captureScreenshot',{format:'png'});
 fs.writeFileSync(path.join(os.tmpdir(),'fix-390.png'), Buffer.from(shot.data,'base64'));
 console.log('shot:', path.join(os.tmpdir(),'fix-390.png'));
 process.exit(0);
})();
