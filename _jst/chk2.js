const fs=require('fs');const {JSDOM}=require('jsdom');
const dom=new JSDOM(fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8'),{runScripts:'dangerously',url:'https://x.test/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};}});
const {window}=dom,{document}=window;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const settle=async()=>{const g=document.getElementById('phoneGrid');for(let i=0;i<200;i++){if(!g||g.dataset.painting==='0')return;await sleep(20);}};
(async()=>{
  await sleep(600); await settle();
  for (const id of ['huawei-nova-12','huawei-mate-x6-collector','huawei-nova-16-se','meizu-21-pro']) {
    const btn=document.querySelector(`#phoneGrid [data-detail="${id}"]`);
    if(!btn){console.log(id,'卡片不存在');continue;}
    btn.click(); await sleep(80);
    const rows=[...document.querySelectorAll('#detailModal .detail-row')].map(r=>r.querySelector('span').textContent+'='+r.querySelector('b').textContent);
    console.log(id,'→',rows.filter(x=>/处理器|电池|充电|重量|存储/.test(x)).join(' | '));
    document.querySelector('#detailModal [data-close]')?.click(); await sleep(20);
  }
  process.exit(0);
})();
