const fs=require('fs');const {JSDOM}=require('jsdom');
const dom=new JSDOM(fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8'),{runScripts:'dangerously',url:'https://x.test/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};}});
const {window}=dom,{document}=window;
const settle=async()=>{const g=document.getElementById('phoneGrid');for(let i=0;i<200;i++){if(!g||g.dataset.painting==='0')return;await new Promise(r=>setTimeout(r,25));}};
(async()=>{
  await new Promise(r=>setTimeout(r,600)); await settle();
  const d=window.PHONE_DATA||[];
  const t=d.find(p=>!p.chip||p.chip==='以官方规格页为准')||d[0];
  document.querySelector(`#phoneGrid [data-detail="${t.id}"]`)?.click();
  setTimeout(()=>{
    const rows=[...document.querySelectorAll('#detailModal .detail-row')].map(r=>r.querySelector('span').textContent+'='+r.querySelector('b').textContent);
    console.log(t.name,'→');
    rows.forEach(x=>console.log('   ',x));
    process.exit(0);
  },300);
})();
