const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8');
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://yishen510.github.io/phone-compare-site/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};}});
const {window}=dom,{document}=window;
const q=s=>document.querySelector(s),qa=s=>[...document.querySelectorAll(s)];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  await sleep(900);
  const d=window.PHONE_DATA;
  const pick=['huawei-nova-16-se','xiaomi-m100','honor-magic7-rsr','asus-rog-9','nio-phone-2','samsung-galaxy-s25-fe','zte-yuanhang-41s','maimang-30'];
  for(const id of pick){
    const p=d.find(x=>x.id===id);
    if(!p){console.log('MISSING',id);continue;}
    q(`#phoneGrid [data-detail="${id}"]`).click(); await sleep(40);
    const tag=q('#detailModal .price-tag')?.textContent;
    const num=q('#detailModal .price-number')?.textContent;
    const key=q('#detailModal')?.textContent||'';
    console.log([p.name,p.type,p.launchMonth,p.priceType,'|',tag,'|',num].join(' | '));
    q('[data-close]').click(); await sleep(25);
  }
  process.exit(0);
})();
