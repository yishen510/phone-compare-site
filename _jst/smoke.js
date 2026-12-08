const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8');
const errs=[];
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://x.test/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};w.addEventListener('error',e=>errs.push(String(e.message)));}});
const {window}=dom,{document}=window;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  await sleep(300);
  const grid=document.getElementById('phoneGrid');
  console.log('300ms 卡片', document.querySelectorAll('.phone-card').length, 'painting', grid.dataset.painting);
  for(let i=0;i<40 && grid.dataset.painting!=='0';i++) await sleep(60);
  console.log('完成 卡片', document.querySelectorAll('.phone-card').length, 'painting', grid.dataset.painting, 'errors', errs.length);
  document.querySelector('[data-view="table"]').click();
  for(let i=0;i<40 && grid.dataset.painting!=='0';i++) await sleep(60);
  console.log('表格 行', document.querySelectorAll('.phone-table tbody tr').length, 'painting', grid.dataset.painting);
  process.exit(0);
})();
