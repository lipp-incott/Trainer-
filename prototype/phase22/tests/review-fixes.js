const {chromium}=require('playwright');const fs=require('fs');
const axeSrc=fs.readFileSync(require.resolve('axe-core/axe.min.js'),'utf8');
(async()=>{const b=await chromium.launch();
const ctx=await b.newContext({viewport:{width:900,height:900},hasTouch:true});
await ctx.addInitScript(()=>{window.__wl=[];window.__vis='visible';Object.defineProperty(document,'visibilityState',{get:()=>window.__vis});
 const mk=()=>{const l=new EventTarget();l.released=false;l.release=async()=>{if(!l.released){l.released=true;window.__wl.push('release');l.dispatchEvent(new Event('release'));}};return l;};
 Object.defineProperty(navigator,'wakeLock',{value:{request:async()=>{window.__wl.push('request');const l=mk();window.__cur=l;return l;}}});});
const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
const R=[];const chk=(n,v,extra='')=>{const line=(v?'PASS ':'FAIL ')+n+(extra?'  ['+extra+']':'');R.push(line);console.log(line);};
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(500);
const ph=p.locator('#phone');
const size=async(w,h)=>{await p.click('#g-reset');await p.click(`[data-size="${w}x${h}"]`);await p.waitForTimeout(250);};
const inView=async(sel,bs='.logbody')=>p.evaluate(([s,bs])=>{const e=document.querySelector(s),c=document.querySelector(bs);if(!e||!c)return false;const a=e.getBoundingClientRect(),r=c.getBoundingClientRect(),ph=document.getElementById('phone').getBoundingClientRect();
 const top=Math.max(r.top,ph.top),bot=Math.min(r.bottom,ph.bottom);return a.top>=top-1&&a.bottom<=bot+1;},[sel,bs]);
// ---------- 1 editing logged sets
console.log('--- 1. Editing logged sets');
await size(390,844);await p.click('#x-bp');await p.fill('#r-0','8');await p.fill('#w-0','135');await p.click('#log-set');await p.click('#rir-2');
await p.fill('#r-0','10');await p.fill('#w-0','140');await p.locator('#w-0').blur();await p.waitForTimeout(200);
chk('"Saved" confirmation shown after editing a logged set',await p.locator('#saved-0').isVisible());
let st=await p.evaluate(()=>{const e=__proto.S().ex[0].sets[0];return e.r+'x'+e.w;});chk('edited logged set stored',st==='10x140',st);
await p.click('#ch-1');await p.click('#ch-0');chk('edit survives leaving and returning',(await p.inputValue('#r-0'))==='10'&&(await p.inputValue('#w-0'))==='140');
await p.fill('#r-0','');await p.locator('#r-0').blur();chk('clearing a logged value restores it, not saved as blank',(await p.inputValue('#r-0'))==='10');
await p.keyboard.press('Escape');await p.waitForTimeout(300);
chk('workout volume reflects the edit (10×140=1,400)',(await p.locator('.prog3').innerText()).includes('1,400'));
// ---------- 2 rest + next set visible
console.log('--- 2. Rest timer + next-set inputs visible together');
for(const [w,h] of [[390,844],[375,667],[320,568],[844,390]]){await size(w,h);await p.click('#x-bp');await p.click('#log-set');await p.waitForTimeout(400);
 const nr=await inView('#r-1'),nw=await inView('#w-1'),big=await inView('.rest [role=timer]'),mini=await p.locator('#mini').isVisible(),ctl=await inView('#r-skip');
 chk(`${w}×${h} next-set reps+weight fully visible`,nr&&nw);chk(`${w}×${h} rest time visible`,big||mini,`docked timer ${big?'visible':'scrolled'}, top-bar timer ${mini?'visible':'hidden'}`);
 chk(`${w}×${h} rest controls (Skip) visible`,ctl);
 await ph.screenshot({path:`/tmp/shots/r_${w}x${h}.png`});
 // answer RIR, check again (common steady state)
 await p.click('#rir-2');await p.waitForTimeout(300);const nr2=await inView('#r-1'),big2=await inView('.rest [role=timer]');chk(`${w}×${h} after RIR: next set + docked timer both visible`,nr2&&big2);
 await p.keyboard.press('Escape');await p.waitForTimeout(200);}
// ---------- 3 no interruptions while typing
console.log('--- 3. Typing is never interrupted');
await size(390,844);await p.click('#x-bp');await p.click('#log-set');await p.click('#rir-3');
await p.click('#r-1');await p.keyboard.type('1');
await p.evaluate(()=>{window.__el=document.activeElement;});
await p.click('#g-err',{noWaitAfter:true}).catch(()=>{});
// clicking g-err moves focus to that button in real life; re-focus and use programmatic toast instead
await p.click('#r-1');await p.evaluate(()=>{window.__el=document.activeElement;});
await p.evaluate(()=>{__proto.S().rest.left=2;});await p.waitForTimeout(2600);
chk('timer expiry: same input element still focused',await p.evaluate(()=>document.activeElement===window.__el&&document.activeElement.id==='r-1'));
chk('timer expiry: "Rest done" message shown',(await p.locator('#toasts').innerText()).includes('Rest done'));
await p.keyboard.type('2');chk('typing continues uninterrupted',(await p.inputValue('#r-1'))==='12',await p.inputValue('#r-1'));
await p.waitForTimeout(3800);chk('toast auto-hide did not steal focus',await p.evaluate(()=>document.activeElement===window.__el));
await p.locator('#r-1').blur();await p.waitForTimeout(200);chk('deferred update applied after leaving the field (rest bar removed)',!(await p.locator('.rest [role=timer]').count()));
await p.keyboard.press('Escape');
// ---------- 4 contrast with axe
console.log('--- 4. Contrast (axe-core color-contrast rule)');
await size(390,844);
const axe=async(label)=>{await p.waitForTimeout(600);await p.addScriptTag({content:axeSrc});const r=await p.evaluate(async()=>{const x=await axe.run('#phone',{runOnly:['color-contrast']});return x.violations.flatMap(v=>v.nodes.map(n=>n.target.join(' ')+' :: '+n.any.map(a=>a.message).join(';')));});chk(`no contrast failures: ${label}`,r.length===0,r.join(' | '));};
await axe('workout tab');await p.click('#x-bp');await p.click('#log-set');await p.waitForTimeout(300);await axe('logging + RIR + rest bar');
await p.click('#rir-2');await p.keyboard.press('Escape');await p.click('#finish');await p.waitForTimeout(400);await axe('finish check sheet');await p.keyboard.press('Escape');
await p.click('#t-overview');await axe('overview');
// ---------- 5 wake lock
console.log('--- 5. Wake lock');
const wl=()=>p.evaluate(()=>{const c=window.__cur;return {log:window.__wl.slice(),held:!!(c&&!c.released)}});
await size(390,844);await p.evaluate(()=>{window.__wl=[];});
await p.click('#t-workout');await p.waitForTimeout(200);let w=await wl();chk('held on live Workout tab',w.held,w.log.join(','));
await p.click('#t-progress');await p.waitForTimeout(200);w=await wl();chk('released on Progress tab',!w.held,w.log.join(','));
await p.click('#t-overview');await p.waitForTimeout(200);w=await wl();chk('not held on Overview',!w.held);
await p.click('#t-workout');await p.click('#x-bp');await p.waitForTimeout(200);w=await wl();chk('held in logging screen',w.held);
const nreq=(await wl()).log.filter(x=>x==='request').length;
await p.click('#log-set');await p.click('#rir-2');await p.waitForTimeout(200);w=await wl();chk('no duplicate requests from re-renders',w.log.filter(x=>x==='request').length===nreq,`${w.log.filter(x=>x==='request').length} requests`);
await p.evaluate(()=>{window.__vis='hidden';window.__cur.release();document.dispatchEvent(new Event('visibilitychange'));});await p.waitForTimeout(150);w=await wl();chk('system release while hidden: not re-requested while hidden',!w.held);
await p.evaluate(()=>{window.__vis='visible';document.dispatchEvent(new Event('visibilitychange'));});await p.waitForTimeout(150);w=await wl();chk('re-acquired when visible again',w.held,w.log.slice(-3).join(','));
await p.keyboard.press('Escape');await p.click('#c-more');await p.click('#m-set');await p.click('#pr-wake');await p.waitForTimeout(150);w=await wl();chk('switch off in Settings releases it',!w.held);
await p.click('#pr-wake');await p.waitForTimeout(150);w=await wl();chk('switch back on (workout screen) re-acquires',w.held);
await p.keyboard.press('Escape');await p.keyboard.press('Escape');await p.waitForTimeout(200);
await p.click('#finish');await p.click('#f-any');await p.waitForTimeout(300);w=await wl();chk('released after finishing the workout',!w.held);
// ---------- 6 gestures with real touch events
console.log('--- 6. Gestures (CDP touch input)');
const cdp=await ctx.newCDPSession(p);
const touch=async(x1,y1,x2,y2,steps=10)=>{await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x1,y:y1}]});for(let i=1;i<=steps;i++){await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x1+(x2-x1)*i/steps,y:y1+(y2-y1)*i/steps}]});await p.waitForTimeout(16);}await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await p.waitForTimeout(400);};
const tab=()=>p.evaluate(()=>__proto.S().tab);
await size(320,568);await p.click('#t-overview');
let pb=await ph.boundingBox();
const sc0=await p.evaluate(()=>document.querySelector('.scroll').scrollTop);
await touch(pb.x+160,pb.y+450,pb.x+165,pb.y+200);const sc1=await p.evaluate(()=>document.querySelector('.scroll').scrollTop);
chk('vertical finger scroll scrolls the page and does not change tab',sc1>sc0&&(await tab())==='overview',`scrollTop ${sc0}→${sc1}, tab ${await tab()}`);
await touch(pb.x+150,pb.y+300,pb.x+175,pb.y+330);chk('small diagonal wobble does not change tab',(await tab())==='overview');
await touch(pb.x+260,pb.y+300,pb.x+60,pb.y+305);chk('positive control: horizontal swipe changes tab',(await tab())==='workout');
await p.click('#t-overview');await touch(pb.x+8,pb.y+300,pb.x+200,pb.y+305);chk('swipe starting at the left screen edge is left to iOS back (no tab change)',(await tab())==='overview');
await p.click('#t-workout');await p.click('#w-more');await p.click('#m-ro');await p.waitForTimeout(300);
const cr=await p.locator('.crow').boundingBox();await touch(cr.x+cr.width-40,cr.y+20,cr.x+40,cr.y+22);chk('reorder mode: swipes do not change tab',(await tab())==='workout'&&await p.evaluate(()=>__proto.S().reorder));
await p.click('#ro-done');await p.click('#x-bp');await p.waitForTimeout(300);
const exi=()=>p.evaluate(()=>__proto.S().log);
const ib=await p.locator('#r-0').boundingBox();await touch(ib.x+ib.width-10,ib.y+20,ib.x-150,ib.y+22);chk('swipe starting on a set input does not change exercise',(await exi())===0);
await p.click('#log-set');await p.click('#rir-2');await p.waitForTimeout(200);
const rb=await p.locator('#r-p10').boundingBox();const left=await p.evaluate(()=>__proto.S().rest.left);await touch(rb.x+rb.width-5,rb.y+20,rb.x-140,rb.y+22);
chk('swipe across rest controls: no exercise change, no accidental tap',(await exi())===0&&await p.evaluate(l=>__proto.S().rest&&__proto.S().rest.left<=l,left));
await p.evaluate(()=>document.querySelector('.logbody').scrollTop=0);await p.waitForTimeout(100);const hb=await p.locator('#lhead').boundingBox();await touch(hb.x+hb.width-40,hb.y+30,hb.x+30,hb.y+32);chk('positive control: swipe on exercise name changes exercise',(await exi())===1);
await p.evaluate(()=>{__proto.S().prefs.swipe=false;__proto.render();});await p.click('#ch-0');const hb2=await p.locator('#lhead').boundingBox();await touch(hb2.x+hb2.width-40,hb2.y+30,hb2.x+30,hb2.y+32);chk('Swipe gestures off: no swipe actions',(await exi())===0);
console.log('ERRORS',errs.length?errs:'none');
fs.writeFileSync('/tmp/shots/t3-results.txt',R.join('\n')+'\nScript errors: '+(errs.length?errs.join('; '):'none')+'\n');
console.log('TOTAL',R.filter(x=>x.startsWith('PASS')).length,'pass',R.filter(x=>x.startsWith('FAIL')).length,'fail');
await b.close();})();
