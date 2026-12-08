const {spawn}=require('child_process');const fs=require('fs');const path=require('path');const os=require('os');const WebSocket=require('ws');
const EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE=process.argv[2],PORT=9680+Math.floor(Math.random()*50);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'edgedt-'));
const child=spawn(EDGE,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions',`--remote-debugging-port=${PORT}`,`--user-data-dir=${profile}`,'--window-size=1440,900','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function tgt(){for(let i=0;i<60;i++){try{const l=await(await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();const p=l.find(t=>t.type==='page');if(p)return p.webSocketDebuggerUrl;}catch(e){}await sleep(200);}throw new Error('no cdp');}
function rpc(ws,id,m,p){return new Promise((res,rej)=>{const on=raw=>{const x=JSON.parse(raw);if(x.id===id){ws.off('message',on);res(x);}};ws.on('message',on);ws.send(JSON.stringify({id,method:m,params:p||{}}));setTimeout(()=>rej(new Error('t')),30000);});}
(async()=>{
 const ws=new WebSocket(await tgt());await new Promise(r=>ws.on('open',r));let id=0;
 const call=async(m,p)=>{const r=await rpc(ws,++id,m,p);if(r.error)throw new Error(r.error.message);return r.result;};
 await call('Page.enable');
 await call('Page.navigate',{url:'file:///'+FILE.replace(/\\/g,'/')});
 await sleep(1500);
 for(const t of ['dark','light']){
   const r=await call('Runtime.evaluate',{expression:`(()=>{try{
     document.documentElement.setAttribute('data-theme','${t}');
     const card=document.querySelector('.phone-card');
     const h3=document.querySelector('.phone-card h3');
     return JSON.stringify({theme:'${t}',themeAttr:document.documentElement.getAttribute('data-theme'),
       cards:document.querySelectorAll('.phone-card').length,
       cardBg:card?getComputedStyle(card).background.slice(0,60):null,
       h3Color:h3?getComputedStyle(h3).color:null,
       bodyBg:getComputedStyle(document.body).backgroundColor,
       painting:(document.getElementById('phoneGrid')||{}).dataset?.painting});
   }catch(e){return JSON.stringify({theme:'${t}',err:String(e).slice(0,120)})}})()`,returnByValue:true});
   console.log(r.result.value);
   await sleep(400);
 }
 ws.close();child.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch(e){}
 process.exit(0);
})().catch(e=>{console.log('ERR',e.message);try{child.kill();}catch(_){}process.exit(1);});
