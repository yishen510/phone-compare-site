const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8');
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://x.test/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};}});
const {window}=dom,{document}=window;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  await sleep(800);
  const d=window.PHONE_DATA||[];
  const priced=d.filter(p=>p.priceCN!=null&&Number.isFinite(Number(p.priceCN)));
  const by=priced.slice().sort((a,b)=>a.priceCN-b.priceCN);
  for(const p of [by[0],by[by.length-1]]){
    console.log('---',p.name,p.priceCN);
    console.log('  pricePeers:',typeof window.pricePeers==='function'?JSON.stringify(window.pricePeers(p,3)).slice(0,220):'NOT EXPOSED');
    const btn=document.querySelector(`#phoneGrid [data-detail="${p.id}"]`);
    console.log('  卡片按钮存在:',!!btn);
    if(btn){btn.click();await sleep(80);
      console.log('  详情标题:',document.querySelector('#detailTitle')?.textContent);
      console.log('  peer-block:',!!document.querySelector('#detailModal .peer-block'),'peer-card:',document.querySelectorAll('#detailModal .peer-card').length);
      document.querySelector('[data-close]').click();await sleep(30);}
  }
  process.exit(0);
})();
