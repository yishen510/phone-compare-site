const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8');
const errs=[];
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://yishen510.github.io/phone-compare-site/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};w.addEventListener('error',e=>errs.push(String(e.message)));}});
const {window}=dom,{document}=window;
const q=s=>document.querySelector(s),qa=s=>[...document.querySelectorAll(s)];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ck=(n,ok,d)=>console.log((ok?'PASS':'FAIL')+'  '+n+(d?'  → '+JSON.stringify(d).slice(0,150):''));
(async()=>{
  await sleep(900);
  const data=window.PHONE_DATA||[];
  const un=data.filter(p=>p.priceType==='price_unavailable');
  ck(`参考价缺失机型 ${un.length} 台`, un.length>0, {n:un.length});
  const t=un[0];
  const card=qa('.phone-card').find(c=>c.querySelector(`[data-detail="${t.id}"]`));
  ck('卡片显示「参考价缺失」标签', !!card && /参考价缺失/.test(card.textContent),
     {label:card&&card.querySelector('.price-label')?.textContent, price:card&&card.querySelector('.card-price strong')?.textContent});
  q(`#phoneGrid [data-detail="${t.id}"]`).click(); await sleep(60);
  ck('详情页价格标签为「参考价缺失 · 参数站未收录」',
     /参考价缺失/.test(q('#detailModal .price-tag')?.textContent||''),
     {tag:q('#detailModal .price-tag')?.textContent, num:q('#detailModal .price-number')?.textContent});
  ck('详情页未把缺失价写成 0 元或负数', !/^[¥￥]?\s*0(\.0+)?$/.test((q('#detailModal .price-number')?.textContent||'').trim()),
     {num:q('#detailModal .price-number')?.textContent});
  q('[data-close]').click(); await sleep(30);

  // 价格升序：缺价机型必须全部排在最后，不能混进低价段
  q('[data-view="table"]').click(); await sleep(60);
  q('.th-sort-btn[data-sort-col="price"]').click(); await sleep(60);
  const rows=qa('.phone-table tbody tr');
  const cells=rows.map(r=>r.children[6].textContent.trim());
  const firstMissing=cells.findIndex(c=>/待核实|缺失/.test(c));
  ck('价格升序时缺价机型全部排在最后',
     firstMissing===-1 || cells.slice(firstMissing).every(c=>/待核实|缺失/.test(c)),
     {firstMissing, total:cells.length});
  const head=cells.slice(0,5);
  ck('价格升序头部是有价机型（未混入缺价）', head.every(c=>!/待核实|缺失/.test(c)), head);

  // 反序：缺价也不能被顶到第一屏
  q('.th-sort-btn[data-sort-col="price"]').click(); await sleep(60);
  const desc=qa('.phone-table tbody tr').map(r=>r.children[6].textContent.trim());
  ck('价格降序时缺价机型同样排在最后',
     desc.slice(-3).every(c=>/待核实|缺失/.test(c)) || desc.findIndex(c=>/待核实|缺失/.test(c))===-1,
     desc.slice(-3));
  ck('无脚本报错',errs.length===0,errs);
  process.exit(0);
})();
