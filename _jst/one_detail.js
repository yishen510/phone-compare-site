const fs=require('fs');const {JSDOM}=require('jsdom');
function mk(f){const h=fs.readFileSync(f,'utf8');const e=[];
 const d=new JSDOM(h,{runScripts:'dangerously',url:'https://x.test/',pretendToBeVisual:true,
  beforeParse(w){w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}));w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=function(){};w.addEventListener('error',x=>e.push(String(x.message)));}});
 return {d,e};}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const A=mk(process.argv[2]),B=mk(process.argv[3]);await sleep(1400);
 const id=process.argv[4];
 const grab=async(c)=>{const {document}=c.d.window;
  for(let i=0;i<100;i++){const g=document.getElementById('phoneGrid');if(g&&g.dataset.painting==='0')break;await sleep(30);}
  const b=document.querySelector(`#phoneGrid [data-detail="${id}"]`);if(!b)return 'NOBUTTON';
  b.click();await sleep(60);
  const m=document.querySelector('#detailModal');
  const t=m?m.textContent.replace(/\s+/g,' ').trim():'NOMODAL';
  document.querySelector('[data-close]')?.click();await sleep(20);return t;};
 const a=await grab(A),b=await grab(B);
 let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;
 console.log('首个差异位置',i);
 console.log('新:',JSON.stringify(a.slice(Math.max(0,i-60),i+60)));
 console.log('旧:',JSON.stringify(b.slice(Math.max(0,i-60),i+60)));
 process.exit(0);
})();
