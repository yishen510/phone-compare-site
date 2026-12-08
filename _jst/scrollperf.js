const {spawn}=require('child_process');const fs=require('fs');const path=require('path');const os=require('os');const WebSocket=require('ws');
const EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE=process.argv[2],PORT=9720+Math.floor(Math.random()*60);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'edgesc-'));
const child=spawn(EDGE,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions',`--remote-debugging-port=${PORT}`,`--user-data-dir=${profile}`,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function tgt(){for(let i=0;i<60;i++){try{const l=await(await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();const p=l.find(t=>t.type==='page');if(p)return p.webSocketDebuggerUrl;}catch(e){}await sleep(200);}throw new Error('no cdp');}
function rpc(ws,id,m,p){return new Promise((res,rej)=>{const on=raw=>{const x=JSON.parse(raw);if(x.id===id){ws.off('message',on);res(x);}};ws.on('message',on);ws.send(JSON.stringify({id,method:m,params:p||{}}));setTimeout(()=>rej(new Error('t')),40000);});}
(async()=>{
 const ws=new WebSocket(await tgt());await new Promise(r=>ws.on('open',r));let id=0;
 const call=async(m,p)=>{const r=await rpc(ws,++id,m,p);if(r.error)throw new Error(r.error.message);return r.result;};
 await call('Page.enable');await call('Performance.enable');
 await call('Emulation.setDeviceMetricsOverride',{width:393,height:852,deviceScaleFactor:3,mobile:true});
 await call('Page.navigate',{url:'file:///'+FILE.replace(/\\/g,'/')});
 for(let i=0;i<400;i++){const r=await call('Runtime.evaluate',{expression:`(()=>{const g=document.getElementById('phoneGrid');return g?g.dataset.painting:'na'})()`,returnByValue:true});if(r.result.value==='0')break;await sleep(25);}

 const measure=async(label)=>{
   const b=Object.fromEntries((await call('Performance.getMetrics')).metrics.map(m=>[m.name,m.value]));
   // 连续滚动 2 秒，每帧 12px，边滚边统计帧间隔
   const res=await call('Runtime.evaluate',{expression:`(()=>new Promise(done=>{
     const se=document.scrollingElement||document.documentElement;
     se.scrollTop=0;
     let frames=0,last=performance.now(),worst=0,sum=0,start=performance.now();
     const step=()=>{
       const now=performance.now();
       const dt=now-last; last=now;
       if(frames>0){sum+=dt; if(dt>worst)worst=dt;}
       frames++;
       se.scrollTop+=14;
       if(now-start<2000)requestAnimationFrame(step);
       else done(JSON.stringify({frames,avg:+(sum/(frames-1)).toFixed(1),worst:+worst.toFixed(1),
         fps:+((frames-1)/((now-start)/1000)).toFixed(1),scrolled:Math.round(se.scrollTop)}));
     };
     requestAnimationFrame(step);
   }))()`,awaitPromise:true,returnByValue:true});
   const a=Object.fromEntries((await call('Performance.getMetrics')).metrics.map(m=>[m.name,m.value]));
   const d={label,...JSON.parse(res.result.value),
     layoutMs:Math.round((a.LayoutDuration-b.LayoutDuration)*1000),
     styleMs:Math.round((a.RecalcStyleDuration-b.RecalcStyleDuration)*1000),
     taskMs:Math.round((a.TaskDuration-b.TaskDuration)*1000)};
   return d;
 };

 // 先预热一次，消除"第一次冷启动"的偏差
 await measure('预热');
 // 强制开启毛玻璃
 await call('Runtime.evaluate',{expression:`(()=>{const s=document.createElement('style');s.id='forceblur';s.textContent='.phone-card{backdrop-filter:blur(22px) saturate(1.6)!important;-webkit-backdrop-filter:blur(22px) saturate(1.6)!important}';document.head.appendChild(s);return 1})()`,returnByValue:true});
 await sleep(300);
 const withBlur=await measure('开启 22px 毛玻璃');
 // 再关掉（当前移动端默认就是关的）
 await call('Runtime.evaluate',{expression:`(()=>{const s=document.getElementById('forceblur');if(s)s.remove();return 1})()`,returnByValue:true});
 await sleep(300);
 const noBlur=await measure('关闭毛玻璃（当前默认）');
 console.log(JSON.stringify([withBlur,noBlur],null,1));
 ws.close();child.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch(e){}
 process.exit(0);
})().catch(e=>{console.log('ERR',e.message);try{child.kill();}catch(_){}process.exit(1);});
