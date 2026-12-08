const {spawn}=require('child_process');const fs=require('fs');const path=require('path');const os=require('os');const WebSocket=require('ws');
const EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE=process.argv[2],PORT=9470+Math.floor(Math.random()*80);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'edgehit-'));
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
   if(!btn)return JSON.stringify({err:'no btn'});
   const se=document.scrollingElement||document.documentElement;
   const r0=btn.getBoundingClientRect();
   se.scrollTop = Math.max(0, r0.top + se.scrollTop - 200);
   const b=btn.getBoundingClientRect();
   const cx=b.left+b.width/2, cy=b.top+b.height/2;
   const probes=[[0,0],[7,0],[-7,0],[0,7],[0,-7],[9,9]];
   const hits=probes.map(([dx,dy])=>{
     const el=document.elementFromPoint(cx+dx,cy+dy);
     const inBtn=!!(el&&(el===btn||btn.contains(el)));
     return {d:dx+','+dy, hit:el?(el.className&&typeof el.className==='string'?el.className.split(' ')[0]:el.tagName):'none', inBtn};
   });
   // 实际点击验证：点外侧 7px 是否触发收藏
   const before=btn.getAttribute('aria-pressed');
   const el=document.elementFromPoint(cx+7,cy);
   if(el&&el!==btn)el.dispatchEvent(new MouseEvent('click',{bubbles:true}));
   const after=document.querySelector('.fav-btn').getAttribute('aria-pressed');
   const se=document.scrollingElement||document.documentElement;
const after=getComputedStyle(btn,'::after');
return JSON.stringify({box:{w:Math.round(b.width),h:Math.round(b.height)},pos:{l:Math.round(b.left),t:Math.round(b.top)},
 scrollY:Math.round(window.scrollY),seScrollTop:Math.round(se.scrollTop),seH:se.scrollHeight,vh:window.innerHeight,
 bodyOverflow:getComputedStyle(document.body).overflow,htmlOverflow:getComputedStyle(document.documentElement).overflow,
 bodyH:Math.round(document.body.getBoundingClientRect().height),
 afterBox:{top:after.top,left:after.left,w:after.width,h:after.height,pos:after.position},
 probes:hits,toggled:before!==afterA});
 })()`,returnByValue:true});
 console.log(JSON.stringify(JSON.parse(r.result.value),null,1));
 ws.close();child.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch(e){}
 process.exit(0);
})().catch(e=>{console.log('ERR',e.message);try{child.kill();}catch(_){}process.exit(1);});
