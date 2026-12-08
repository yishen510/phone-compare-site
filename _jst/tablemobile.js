const {spawn}=require('child_process');const fs=require('fs');const path=require('path');const os=require('os');const WebSocket=require('ws');
const EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE=process.argv[2],PORT=9560+Math.floor(Math.random()*60);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'edgetm-'));
const child=spawn(EDGE,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions',`--remote-debugging-port=${PORT}`,`--user-data-dir=${profile}`,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function tgt(){for(let i=0;i<60;i++){try{const l=await(await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();const p=l.find(t=>t.type==='page');if(p)return p.webSocketDebuggerUrl;}catch(e){}await sleep(200);}throw new Error('no cdp');}
function rpc(ws,id,m,p){return new Promise((res,rej)=>{const on=raw=>{const x=JSON.parse(raw);if(x.id===id){ws.off('message',on);res(x);}};ws.on('message',on);ws.send(JSON.stringify({id,method:m,params:p||{}}));setTimeout(()=>rej(new Error('t')),30000);});}
const VIEWS=[[375,667,'iPhone SE'],[393,852,'iPhone 15'],[768,1024,'iPad mini'],[1440,900,'桌面']];
(async()=>{
 const ws=new WebSocket(await tgt());await new Promise(r=>ws.on('open',r));let id=0;
 const call=async(m,p)=>{const r=await rpc(ws,++id,m,p);if(r.error)throw new Error(r.error.message);return r.result;};
 await call('Page.enable');
 const out=[];
 for(const [w,h,label] of VIEWS){
  await call('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:2,mobile:w<800});
  await call('Page.navigate',{url:'file:///'+FILE.replace(/\\/g,'/')});
  for(let i=0;i<300;i++){const r=await call('Runtime.evaluate',{expression:`(()=>{const g=document.getElementById('phoneGrid');return g?g.dataset.painting:'na'})()`,returnByValue:true});if(r.result.value==='0')break;await sleep(20);}
  const r=await call('Runtime.evaluate',{expression:`(()=>{
    document.querySelector('[data-view="table"]')?.click();
    const de=document.documentElement, iw=window.innerWidth;
    const wrap=document.querySelector('.table-wrap');
    const table=document.querySelector('.phone-table');
    const wb=wrap?wrap.getBoundingClientRect():null;
    const tb=table?table.getBoundingClientRect():null;
    const cs=wrap?getComputedStyle(wrap):null;
    return JSON.stringify({
      vw:iw, docScrollW:de.scrollWidth, pageOverflow:de.scrollWidth>iw+2,
      wrapW:wb?Math.round(wb.width):0, tableW:tb?Math.round(tb.width):0,
      wrapOverflowX:cs?cs.overflowX:'', canHScroll:wb?Math.round(wrap.scrollWidth):0,
      rows:document.querySelectorAll('.phone-table tbody tr').length,
      firstRowCells:document.querySelectorAll('.phone-table tbody tr')[0]?.children.length||0,
    });
  })()`,returnByValue:true});
  out.push({view:`${label} ${w}x${h}`,...JSON.parse(r.result.value||'{}')});
 }
 console.log(JSON.stringify(out,null,1));
 ws.close();child.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch(e){}
 process.exit(0);
})().catch(e=>{console.log('ERR',e.message);try{child.kill();}catch(_){}process.exit(1);});
