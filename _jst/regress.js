const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync('D:/Codex/_deploy_phone/index.html','utf8');
const errors=[];
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://yishen510.github.io/phone-compare-site/',pretendToBeVisual:true,
  beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};
  w.addEventListener('error',e=>errors.push(String(e.message)));}});
const {window}=dom,{document}=window;
const q=s=>document.querySelector(s),qa=s=>[...document.querySelectorAll(s)];
setTimeout(()=>{
  q('[data-view="table"]').click();
  const sel=q('#sortSelect');
  const opts=[...sel.options].filter(o=>!o.disabled).map(o=>o.value);
  const out={};
  for(const v of opts){
    sel.value=v; sel.dispatchEvent(new window.Event('input',{bubbles:true}));
    const rows=qa('.phone-table tbody tr');
    out[v]={rows:rows.length,first3:rows.slice(0,3).map(tr=>tr.children[0].textContent.trim()).map((n,i)=>n)};
  }
  // 卡片视图 + 搜索 + 推荐面板仍可用
  q('[data-view="cards"]').click();
  out.cardCount=qa('.phone-card').length;
  const inp=q('#searchInput');
  inp.value='小米'; inp.dispatchEvent(new window.Event('input',{bubbles:true}));
  out.searchXiaomi=qa('.phone-card').length;
  inp.value=''; inp.dispatchEvent(new window.Event('input',{bubbles:true}));
  out.afterClear=qa('.phone-card').length;
  // 收藏 + 对比仍工作
  const fav=q('.fav-btn'); if(fav){fav.click(); out.favOk=fav.classList.contains('is-on')||q('.fav-btn').getAttribute('aria-pressed')==='true';}
  out.errors=errors;
  console.log(JSON.stringify(out,null,1));
  process.exit(0);
},1200);
