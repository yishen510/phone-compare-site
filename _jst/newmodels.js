const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8');
const errors=[];
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://yishen510.github.io/phone-compare-site/',pretendToBeVisual:true,
  beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};
  w.addEventListener('error',e=>errors.push(String(e.message)));}});
const {window}=dom,{document}=window;
const q=s=>document.querySelector(s),qa=s=>[...document.querySelectorAll(s)];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  await sleep(900);
  const ids=['oneplus-15t','oneplus-ace6-ultra','oneplus-turbo6x','oneplus-turbo6x-pro','oneplus-ace6t','oneplus-ace6'];
  const out={};
  for(const id of ids){
    const card=q(`#phoneGrid [data-detail="${id}"]`);
    if(!card){ out[id]={card:false}; continue; }
    card.click(); await sleep(40);
    const rows=qa('#detailModal .detail-row').length;
    const specGroups=qa('#detailModal .spec-group, #detailModal details').length;
    out[id]={
      card:true, title:(q('#detailTitle')||{}).textContent,
      price:(q('#detailModal .price-number')||{}).textContent,
      detailRows:rows, specGroups,
      peers:qa('#detailModal .peer-card').length,
      peerCaption:(q('#detailModal .peer-head span')||{}).textContent||null,
      firstSpec:(q('#detailModal .detail-row b')||{}).textContent
    };
  }
  // 电池 ≥10000mAh 筛选：应只留下大电池机型
  q('[data-close]')&&q('[data-close]').click();
  const inp=q('#hwBattery');
  out.batteryFilterInput=!!inp;
  if(inp){ inp.value='10000'; inp.dispatchEvent(new window.Event('input',{bubbles:true})); await sleep(250);
    out.batteryFilter={cards:qa('.phone-card').length,names:qa('.phone-card h3').slice(0,8).map(h=>h.textContent)}; }
  out.errors=errors;
  console.log(JSON.stringify(out,null,1));
  process.exit(0);
})();
