const {spawn}=require('child_process');const fs=require('fs');const path=require('path');const os=require('os');const WebSocket=require('ws');
const EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE=process.argv[2],PORT=9420+Math.floor(Math.random()*80);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'edgetap-'));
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
 for(let i=0;i<300;i++){const r=await call('Runtime.evaluate',{expression:`(()=>{const g=document.getElementById('phoneGrid');return g?g.dataset.painting:'na'})()`,returnByValue:true});if(r.result.value==='0')break;await sleep(20);}
 const r=await call('Runtime.evaluate',{expression:`(()=>{
   const small={};
   document.querySelectorAll('button,a,[role="button"],label').forEach(e=>{
     const b=e.getBoundingClientRect();
     if(!(b.width>0&&b.height>0))return;
     if(b.height<28||b.width<28){
       const k=(e.className&&typeof e.className==='string'?e.className.split(' ').slice(0,2).join('.'):e.tagName)+' '+Math.round(b.width)+'x'+Math.round(b.height);
       small[k]=(small[k]||0)+1;
     }
   });
   const top=Object.entries(small).sort((a,b)=>b[1]-a[1]).slice(0,10);
   const card=document.querySelector('.phone-card');
   const cb=card?card.getBoundingClientRect():null;
   const cs=card?getComputedStyle(card):null;
   const clipped=[];
   if(card){card.querySelectorAll('*').forEach(el=>{
     if(el.scrollWidth>el.clientWidth+1 && getComputedStyle(el).overflow!=='visible'){
       clipped.push((el.className||el.tagName).toString().slice(0,26));
     }});}
   return JSON.stringify({smallTop:top,cardW:cb?Math.round(cb.width):0,cardH:cb?Math.round(cb.height):0,
     cardPad:cs?cs.padding:'',clipped:[...new Set(clipped)].slice(0,8)});
 })()`,returnByValue:true});
 console.log(JSON.stringify(JSON.parse(r.result.value),null,1));
 ws.close();child.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch(e){}
 process.exit(0);
})().catch(e=>{console.log('ERR',e.message);try{child.kill();}catch(_){}process.exit(1);});
