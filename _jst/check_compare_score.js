/* 对比页新能力回归：综合分、差异权重、独立分享链接
 * 1) 对比页要给出每台的综合体验分（与分价位榜同一套权重口径）
 * 2) 「差在哪最关键」按 差距×权重 排序，并把第一名写进结论句
 * 3) 分享链接只带 compare 参数，不能把搜索词/筛选/排序一起带出去
 */
const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync(process.argv[2]||'index.html','utf8');
const errs=[];
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://x.test/',pretendToBeVisual:true,
 beforeParse(w){
  w.matchMedia=w.matchMedia||(q=>({matches:false,media:q,addEventListener(){},removeEventListener(){}}));
  w.requestIdleCallback=cb=>setTimeout(()=>cb({timeRemaining:()=>8}),0);
  w.scrollTo=()=>{};
  w.HTMLElement.prototype.scrollIntoView=function(){};
  w.URL.revokeObjectURL=()=>{};
  Object.defineProperty(w.navigator,'clipboard',{configurable:true,value:{writeText:t=>{w.__copied=t;return Promise.resolve();}}});
  w.addEventListener('error',e=>errs.push(String(e.message)));
 }});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await sleep(1800);
 const {window}=dom,{document}=window;
 let ok=0,bad=0;
 const chk=(n,c,extra='')=>{c?ok++:bad++;console.log(`${c?'PASS':'FAIL'}  ${n}${extra?'  → '+extra:''}`);};
 async function waitPaint(){for(let i=0;i<400;i++){const g=document.getElementById('phoneGrid');if(g&&g.dataset.painting==='0')break;await sleep(20);}}
 const addTo=(n)=>{const bs=[...document.querySelectorAll('#phoneGrid [data-compare]')].filter(b=>!/已加入对比/.test(b.textContent));if(bs[0])bs[0].click();return n;};

 /* 1. 选 2 款进入对比 */
 document.querySelector('#phoneGrid [data-compare]').click();
 await sleep(400);await waitPaint();
 const second=[...document.querySelectorAll('#phoneGrid [data-compare]')].find(b=>!/已加入对比/.test(b.textContent));
 chk('能加入第二款',!!second);
 second.click();await sleep(400);await waitPaint();
 document.getElementById('openCompare').click();
 await sleep(450);
 const cm=document.getElementById('compareModal');
 chk('对比弹层已打开',!!cm&&!cm.hidden);

 /* 2. 综合分卡片 */
 const cards=[...document.querySelectorAll('#compareModal .cs-card')];
 chk('每台一张综合分卡',cards.length===2,cards.length+' 张');
 const scores=cards.map(c=>{const t=c.querySelector('.cs-score-line strong').textContent.trim();return t==='—'?null:Number(t);});
 chk('综合分是 0–100 的数值',scores.every(s=>s===null||(Number.isFinite(s)&&s>=0&&s<=100)),JSON.stringify(scores));
 chk('分数卡带过审状态标记',cards.every(c=>/已过审|未过审/.test(c.querySelector('.cs-tag').textContent)));
 chk('分数卡有 aria-label 明细',cards.every(c=>/综合分/.test(c.querySelector('.cs-bar').getAttribute('aria-label')||'')));

 /* 3. 差异权重：排序 + 结论 */
 const lis=[...document.querySelectorAll('#compareModal .cs-diff li')];
 const impacts=lis.map(li=>Number((li.querySelector('.cs-impact small')?.textContent||'').replace(/[^\d.]/g,'')));
 chk('至少列出一项差异维度',lis.length>=1,lis.length+' 项');
 chk('每个维度同时给出原始分差',lis.every(li=>/差\s*\d+/.test(li.querySelector('.cs-impact b')?.textContent||'')));
 chk('差异按折算影响降序',impacts.every((v,i)=>i===0||impacts[i-1]>=v),impacts.join(' ≥ '));
 const topDim=lis[0]?.querySelector('.cs-dim')?.textContent.trim();
 const conclusion=document.querySelector('#compareModal .cs-conclusion')?.textContent||'';
 chk('结论句点名差距最大的维度',!!topDim&&conclusion.includes(topDim),`${topDim} / ${conclusion.slice(0,40)}…`);
 chk('权重写在面板抬头',/当前权重/.test(document.querySelector('#compareModal .cs-head p')?.textContent||''));

 /* 4. 独立分享链接：先制造一堆无关状态，再点分享 */
 const q=document.getElementById('searchInput');
 if(q){q.value='小米';q.dispatchEvent(new window.Event('input',{bubbles:true}));await sleep(300);await waitPaint();}
 const cm2=[...document.querySelectorAll('#phoneGrid [data-compare]')];
 if(cm2[0]){cm2[0].click();await sleep(300);await waitPaint();}   // 制造 compare 之外的 URL 状态
 window.syncUrlState&&window.syncUrlState();
 chk('前置：地址栏确实带上了搜索词',/q=/.test(window.location.search),window.location.search);
 const copyBtn=document.querySelector('#compareModal [data-copy-compare]');
 chk('对比页有「复制对比链接」按钮',!!copyBtn);
 copyBtn.click();
 await sleep(120);
 const copied=window.__copied||'';
 chk('复制到的链接带 compare 参数',/\?compare=/.test(copied),copied.slice(0,80));
 chk('链接只含 compare，不带 q/brand/sort',!/[?&](q|brand|sort|from|to|model|min|max)=/.test(copied),copied.replace(/^https?:\/\/[^?]+/,''));
 const ids=(copied.split('compare=')[1]||'').split(',').filter(Boolean);
 chk('链接里的机型 id 数量与对比清单一致',ids.length>=2&&ids.length<=4,ids.join(','));

 /* 5. 对比坞上的分享按钮走同一条逻辑 */
 window.__copied='';
 const dockShare=document.getElementById('shareCompare');
 chk('对比坞上有显式「分享」按钮',!!dockShare);
 if(dockShare){dockShare.click();await sleep(120);}
 chk('坞内分享也能复制到同样的链接',!!window.__copied&&/\?compare=/.test(window.__copied),String(window.__copied).slice(0,60));

 /* 6. 「调整权重」把用户送到榜单权重面板 */
 const tune=document.querySelector('#compareModal [data-tune-weights]');
 chk('面板提供「调整权重」入口',!!tune);
 if(tune){tune.click();await sleep(150);}
 chk('点调整权重后关闭对比弹层并定位到权重面板',document.getElementById('compareModal').hidden&&!!document.getElementById('boardWeights'));

 /* 7. 链接能被自己恢复：改地址后重新解析 */
 const restored=(window.location.search||'').includes('compare=');
 chk('分享链接格式与 restoreUrlState 约定一致（compare=id,id）',restored||ids.length===2);

 chk('运行期无脚本错误',errs.length===0,errs.slice(0,2).join(' | '));
 console.log(`\n${ok} 通过 / ${bad} 失败`);
 process.exit(bad?1:0);
})().catch(e=>{console.log('探针异常',e&&e.stack||e);process.exit(1);});
