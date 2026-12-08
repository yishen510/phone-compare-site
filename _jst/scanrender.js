/** 全站渲染体检：逐台打开详情，找 undefined / null / NaN / [object Object] / 空链接 等坏值 */
const fs=require('fs');const {JSDOM}=require('jsdom');
const file=process.argv[2]||'D:/Codex/_deploy_phone/index.html';
const html=fs.readFileSync(file,'utf8');
const errs=[];
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://yishen510.github.io/phone-compare-site/',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};w.addEventListener('error',e=>errs.push(String(e.message)));}});
const {window}=dom,{document}=window;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const settle=async()=>{const g=document.getElementById('phoneGrid');for(let i=0;i<200;i++){if(!g||g.dataset.painting==='0')return;await sleep(20);}};
(async()=>{
  await sleep(400); await settle();
  const data=window.PHONE_DATA||[];
  const BAD=/undefined|\bnull\b|NaN|\[object Object\]/;
  const issues=[];
  // 卡片层
  for(const c of document.querySelectorAll('.phone-card')){
    const t=c.textContent;
    if(BAD.test(t)) issues.push({where:'card',id:(c.querySelector('[data-detail]')||{}).dataset?.detail,hit:t.match(BAD)[0],ctx:t.replace(/\s+/g,' ').slice(0,90)});
    const a=c.querySelector('.card-source a');
    if(a&&(!a.getAttribute('href')||a.getAttribute('href')==='#')) issues.push({where:'card-source-link',id:(c.querySelector('[data-detail]')||{}).dataset?.detail});
  }
  console.log('卡片扫描完成，可疑',issues.length);
  // 详情层
  let detailBad=0;
  for(const p of data){
    const btn=document.querySelector(`#phoneGrid [data-detail="${p.id}"]`);
    if(!btn){issues.push({where:'nobutton',id:p.id});continue;}
    btn.click(); await sleep(6);
    const m=document.getElementById('detailModal');
    const t=m?m.textContent:'';
    if(BAD.test(t)){detailBad++; const hit=t.match(BAD)[0]; issues.push({where:'detail',id:p.id,name:p.name,hit,ctx:t.replace(/\s+/g,' ').slice(0,110)});}
    if(!m||!m.querySelector('.spec-group')) issues.push({where:'detail-empty-specs',id:p.id,name:p.name});
    const close=document.querySelector('#detailModal [data-close]'); if(close)close.click();
    await sleep(4);
  }
  console.log('详情扫描完成，坏值',detailBad);
  // 表格层
  document.querySelector('[data-view="table"]').click(); await sleep(200);
  for(const tr of document.querySelectorAll('.phone-table tbody tr')){
    const t=tr.textContent;
    if(BAD.test(t)) issues.push({where:'table',hit:t.match(BAD)[0],ctx:t.replace(/\s+/g,' ').slice(0,90)});
  }
  const byWhere={};
  for(const i of issues) byWhere[i.where]=(byWhere[i.where]||0)+1;
  console.log(JSON.stringify({total:issues.length,byWhere,sample:issues.slice(0,12),errors:errs.slice(0,3)},null,1));
  process.exit(0);
})();
