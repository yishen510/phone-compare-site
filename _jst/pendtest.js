const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8');
const errs=[];
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://yishen510.github.io/phone-compare-site/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};w.addEventListener('error',e=>errs.push(String(e.message)));}});
const {window}=dom,{document}=window;
const q=s=>document.querySelector(s),qa=s=>[...document.querySelectorAll(s)];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ck=(n,ok,d)=>console.log((ok?'PASS':'FAIL')+'  '+n+(d?'  → '+JSON.stringify(d).slice(0,130):''));
(async()=>{
  await sleep(900);
  const data=window.PHONE_DATA||[];
  const pend=data.filter(p=>p.priceType==='price_pending');
  ck(`价格待核机型 ${pend.length} 台`, pend.length>0, {n:pend.length});
  const t=pend[0];
  const card=qa('.phone-card').find(c=>c.querySelector(`[data-detail="${t.id}"]`));
  ck('卡片显示「价格待核」标签与待核实金额', !!card && /价格待核/.test(card.textContent) && /待核实/.test(card.textContent),
     {label:card&&card.querySelector('.price-label')?.textContent, price:card&&card.querySelector('.price-card, .card-price strong')?.textContent});
  // 详情
  q(`#phoneGrid [data-detail="${t.id}"]`).click(); await sleep(50);
  ck('详情页价格标签为「价格待核 · 厂商未公布」', /价格待核/.test(q('#detailModal .price-tag')?.textContent||''),
     {tag:q('#detailModal .price-tag')?.textContent, num:q('#detailModal .price-number')?.textContent});
  q('[data-close]').click(); await sleep(30);
  // 价格排序：待核排最后
  q('[data-view="table"]').click(); await sleep(50);
  q('.th-sort-btn[data-sort-col="price"]').click(); await sleep(50);
  const cells=qa('.phone-table tbody tr').map(r=>r.children[6].textContent.trim());
  const firstPending=cells.findIndex(c=>/待核实/.test(c));
  ck('价格升序时待核机型排在最后', firstPending===-1 || cells.slice(firstPending).every(c=>/待核实/.test(c)), {firstPending, total:cells.length});
  ck('无脚本报错',errs.length===0,errs);
  process.exit(0);
})();
