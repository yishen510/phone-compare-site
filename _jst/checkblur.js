const {spawn}=require('child_process');const fs=require('fs');const path=require('path');const os=require('os');const WebSocket=require('ws');
const EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE=process.argv[2],PORT=9760+Math.floor(Math.random()*50);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'edgecb-'));
const child=spawn(EDGE,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions',`--remote-debugging-port=${PORT}`,`--user-data-dir=${profile}`,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function tgt(){for(let i=0;i<60;i++){try{const l=await(await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();const p=l.find(t=>t.type==='page');if(p)return p.webSocketDebuggerUrl;}catch(e){}await sleep(200);}throw new Error('no cdp');}
function rpc(ws,id,m,p){return new Promise((res,rej)=>{const on=raw=>{const x=JSON.parse(raw);if(x.id===id){ws.off('message',on);res(x);}};ws.on('message',on);ws.send(JSON.stringify({id,method:m,params:p||{}}));setTimeout(()=>rej(new Error('t')),30000);});}
(async()=>{
 const ws=new WebSocket(await tgt());await new Promise(r=>ws.on('open',r));let id=0;
 const call=async(m,p)=>{const r=await rpc(ws,++id,m,p);if(r.error)throw new Error(r.error.message);return r.result;};
 await call('Page.enable');
 for(const w of [393,1440]){
   await call('Emulation.setDeviceMetricsOverride',{width:w,height:852,deviceScaleFactor:2,mobile:w<800});
   await call('Page.navigate',{url:'file:///'+FILE.replace(/\\/g,'/')});
   await sleep(1400);
   const r=await call('Runtime.evaluate',{expression:`(()=>{const c=document.querySelector('.phone-card');const cs=getComputedStyle(c);
     return JSON.stringify({vw:window.innerWidth,mq720:window.matchMedia('(max-width:720px)').matches,
       blur:cs.backdropFilter||cs.webkitBackdropFilter,bg:cs.backgroundImage.slice(0,50)});})()`,returnByValue:true});
   console.log(w,'→',r.result.value);
 }
 ws.close();child.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch(e){}
 process.exit(0);
})().catch(e=>{console.log('ERR',e.message);try{child.kill();}catch(_){}process.exit(1);});
