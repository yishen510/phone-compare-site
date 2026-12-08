const {spawn}=require('child_process');const fs=require('fs');const path=require('path');const os=require('os');const WebSocket=require('ws');
const EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE=process.argv[2],PORT=9620+Math.floor(Math.random()*60);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'edgecc-'));
const child=spawn(EDGE,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions',`--remote-debugging-port=${PORT}`,`--user-data-dir=${profile}`,'--window-size=1440,900','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function tgt(){for(let i=0;i<60;i++){try{const l=await(await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();const p=l.find(t=>t.type==='page');if(p)return p.webSocketDebuggerUrl;}catch(e){}await sleep(200);}throw new Error('no cdp');}
function rpc(ws,id,m,p){return new Promise((res,rej)=>{const on=raw=>{const x=JSON.parse(raw);if(x.id===id){ws.off('message',on);res(x);}};ws.on('message',on);ws.send(JSON.stringify({id,method:m,params:p||{}}));setTimeout(()=>rej(new Error('t')),30000);});}
const PROBE=`
  const lum=c=>{const[r,g,b]=c.map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)});return 0.2126*r+0.7152*g+0.0722*b;};
  const parse=s=>{const m=s.match(/rgba?\\(([^)]+)\\)/);if(!m)return null;const p=m[1].split(',').map(x=>parseFloat(x));return {rgb:p.slice(0,3),a:p.length>3?p[3]:1};};
  const bgOf=el=>{let n=el;while(n&&n!==document.documentElement){const b=parse(getComputedStyle(n).backgroundColor);if(b&&b.a>0.5)return b.rgb;n=n.parentElement;}return [23,27,33];};
  const ratio=(fg,bg)=>{const l1=lum(fg),l2=lum(bg);const hi=Math.max(l1,l2),lo=Math.min(l1,l2);return (hi+0.05)/(lo+0.05);};
  const pick=(sel,label)=>{const el=document.querySelector(sel);if(!el)return null;const cs=getComputedStyle(el);
    const fg=parse(cs.color);if(!fg)return null;
    return {label,color:cs.color,size:cs.fontSize,weight:cs.fontWeight,ratio:+ratio(fg.rgb,bgOf(el)).toFixed(2)};};
  const items=[pick('.phone-card h3','卡片机型名'),pick('.card-specs small','卡片参数标签'),
    pick('.card-specs strong','卡片参数值'),pick('.price-label','价格标签'),pick('.card-price strong','价格数值'),
    pick('.card-type','卡片副标题'),pick('.card-source a','来源链接'),pick('.card-brand','品牌标签'),
    pick('h1','主标题'),pick('.lede','导语')].filter(Boolean);
  JSON.stringify(items)
`;
(async()=>{
 const ws=new WebSocket(await tgt());await new Promise(r=>ws.on('open',r));let id=0;
 const call=async(m,p)=>{const r=await rpc(ws,++id,m,p);if(r.error)throw new Error(r.error.message);return r.result;};
 await call('Page.enable');
 await call('Page.navigate',{url:'file:///'+FILE.replace(/\\/g,'/')});
 for(let i=0;i<300;i++){const r=await call('Runtime.evaluate',{expression:`(()=>{const g=document.getElementById('phoneGrid');return g?g.dataset.painting:'na'})()`,returnByValue:true});if(r.result.value==='0')break;await sleep(20);}
 const out={};
 for(const theme of ['dark','light']){
   await call('Runtime.evaluate',{expression:`document.documentElement.setAttribute('data-theme','${theme}');void 0`,returnByValue:true});
   await sleep(300);
   for(let k=0;k<200;k++){const q=await call('Runtime.evaluate',{expression:`(()=>{const g=document.getElementById('phoneGrid');return g?g.dataset.painting:'na'})()`,returnByValue:true});if(q.result.value==='0')break;await sleep(25);}
   await sleep(120);
   const r=await call('Runtime.evaluate',{expression:PROBE,returnByValue:true});
   out[theme]=JSON.parse(r.result.value||'[]');
 }
 console.log(JSON.stringify(out,null,1));
 ws.close();child.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch(e){}
 process.exit(0);
})().catch(e=>{console.log('ERR',e.message);try{child.kill();}catch(_){}process.exit(1);});
