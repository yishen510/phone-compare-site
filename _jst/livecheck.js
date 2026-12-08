const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync(process.argv[2],'utf8');
const errs=[];
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://yishen510.github.io/phone-compare-site/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};w.addEventListener('error',e=>errs.push(String(e.message)));}});
const {window}=dom,{document}=window;
setTimeout(()=>{
  const d=window.PHONE_DATA||[];
  console.log(JSON.stringify({records:d.length,cards:document.querySelectorAll('.phone-card').length,
    rows:document.querySelectorAll('.phone-table tbody tr').length,
    pending:d.filter(p=>p.priceType==='price_pending').length,
    unavailable:d.filter(p=>p.priceType==='price_unavailable').length,
    errors:errs.slice(0,3)}));
  process.exit(0);
},1200);
