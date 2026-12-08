const {spawn}=require('child_process');const fs=require('fs');const path=require('path');const os=require('os');const WebSocket=require('ws');
const EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE=process.argv[2],PORT=9520+Math.floor(Math.random()*60);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'edgeh2-'));
const child=spawn(EDGE,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions',`--remote-debugging-port=${PORT}`,`--user-data-dir=${profile}`,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function tgt(){for(let i=0;i<60;i++){try{const l=await(await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();const p=l.find(t=>t.type==='page');if(p)return p.webSocketDebuggerUrl;}catch(e){}await sleep(200);}throw new Error('no cdp');}
function rpc(ws,id,m,p){return new Promise((res,rej)=>{const on=raw=>{const x=JSON.parse(raw);if(x.id===id){ws.off('message',on);res(x);}};ws.on('message',on);ws.send(JSON.stringify({id,method:m,params:p||{}}));setTimeout(()=>rej(new Error('t')),30000);});}
(async()=>{
 const ws=new WebSocket(await tgt());await new Promise(r=>ws.on('open',r));let id=0;
 const call=async(m,p)=>{const r=await rpc(ws,++id,m,p);if(r.error)throw new Error(r.error.message);return r.result;};
 await call('Page.enable');
 await call('Emulation.setDeviceMetricsOverride',{width:375,height:667,deviceScaleFactor:2,mobile:true});
 await call('Page.navigate',{url:'file:///'+FILE.replace(/\\/g,'/')});
 for(let i=0;i<400;i++){const r=await call('Runtime.evaluate',{expression:`(()=>{const g=document.getElementById('phoneGrid');return g?g.dataset.painting:'na'})()`,returnByValue:true});if(r.result.value==='0')break;await sleep(20);}
 const r=await call('Runtime.evaluate',{expression:`(()=>{
   const btn=document.querySelector('.fav-btn');
   const a=getComputedStyle(btn,'::after');
   const src=document.querySelector('.card-source a');
   const bsrc=src.getBoundingClientRect();
   const se=document.scrollingElement||document.documentElement;
   // 用 range 把按钮滚进视口（scrollIntoView 在此页无效，改用锚点滚动）
   btn.scrollIntoView({block:'start'});
   const b2=btn.getBoundingClientRect();
   const cx=b2.left+b2.width/2, cy=b2.top+b2.height/2;
   const probe=(dx,dy)=>{const el=document.elementFromPoint(cx+dx,cy+dy);return el?(el===btn||btn.contains(el)?'BTN':(el.className&&typeof el.className==='string'?el.className.split(' ')[0]:el.tagName)):'none';};
   return JSON.stringify({
     btnBox:{w:Math.round(b2.width),h:Math.round(b2.height)},
     afterStyle:{content:a.content,w:a.width,h:a.height,top:a.top,left:a.left,pos:a.position},
     hitCenter:probe(0,0), hitRight7:probe(7,0), hitLeft7:probe(-7,0), hitDown7:probe(0,7),
     sourceLinkH:Math.round(bsrc.height),
     canScroll:se.scrollHeight>se.clientHeight, scrollH:se.scrollHeight, clientH:se.clientHeight,
     bodyOverflow:getComputedStyle(document.body).overflow,
   });
 })()`,returnByValue:true});
 console.log(JSON.stringify(JSON.parse(r.result.value),null,1));
 ws.close();child.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch(e){}
 process.exit(0);
})().catch(e=>{console.log('ERR',e.message);try{child.kill();}catch(_){}process.exit(1);});
