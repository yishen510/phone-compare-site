const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8');
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://x.test/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=q=>({matches:false,media:q,addEventListener(){},removeEventListener(){}});
  w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};
  w.HTMLElement.prototype.scrollIntoView=function(){};w.URL.revokeObjectURL=()=>{};}});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await sleep(1800);
 const {window}=dom; const document=window.document;
 // 用搜索框筛出指定机型再点开，确保进的是有缺口的那台
 const targets=[['sam-24u','Galaxy S24 Ultra'],['vivo-x300','X300'],['honor-win-rt2','WIN RT2']];
 for (const [id,key] of targets){
  const inp=document.getElementById('searchInput');
  if(inp){inp.value=key;inp.dispatchEvent(new window.Event('input',{bubbles:true}));await sleep(500);}
  const btn=document.querySelector(`#phoneGrid [data-detail]`);
  if(!btn){console.log(id,'未找到卡片');continue;}
  btn.click();await sleep(600);
  const dm=document.getElementById('detailModal');
  const name=dm.querySelector('h2,h3,.detail-title')?.textContent.trim().slice(0,26);
  const gap=dm.querySelector('.gap-note');
  console.log(id,'→',name,'|',gap?gap.textContent.replace(/\s+/g,' ').slice(0,160):'（无缺口块）');
  const close=dm.querySelector('[data-close],#detailClose,.detail-close');
  if(close){close.click();await sleep(300);}
 }
})();
