const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:900,height:900},hasTouch:true});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(800);
const ph=p.locator('#phone');const s=async n=>{await p.waitForTimeout(400);await ph.screenshot({path:'/tmp/shots/p_'+n+'.png'});};
const out=[];const chk=(n,v)=>console.log((v?'PASS ':'FAIL ')+n);
await s('workout');
await p.click('#x-bp');await s('log');
chk('log focus on title',await p.evaluate(()=>document.activeElement.id)==='lg-title');
await p.fill('#r-0','9');await p.click('#log-set');await s('rest');
chk('set2 visible during rest',await p.locator('#r-1').isVisible());
const box=await p.locator('#r-1').boundingBox(),pb=await ph.boundingBox();chk('set2 inside viewport '+JSON.stringify(box),box.y+box.height<pb.y+pb.height);
chk('rir buttons',await p.locator('#rir-2').isVisible());
await p.click('#rir-2');await s('rest2');
chk('rir folded',!(await p.locator('#rir-2').count()));
chk('rir tag',(await p.locator('.rirtag').innerText()).includes('RIR 2'));
// exercise swipe on header with mouse drag
const hb=await p.locator('#lhead').boundingBox();
await p.mouse.move(hb.x+hb.width*0.7,hb.y+40);await p.mouse.down();await p.mouse.move(hb.x+hb.width*0.4,hb.y+42,{steps:5});await p.mouse.move(hb.x+hb.width*0.1,hb.y+44,{steps:5});await p.mouse.up();
await p.waitForTimeout(400);chk('swipe to next ex',(await p.locator('#lg-title').innerText())==='Pendlay Row');await s('swiped');
// More sheet and back
await p.click('#lg-more');chk('sheet focus',await p.evaluate(()=>document.activeElement.id)==='sh-title');chk('dialog role',await p.locator('#sheet[role=dialog]').count()===1);await s('more');
await p.click('#g-back');await p.waitForTimeout(400);chk('back closes sheet',!(await p.locator('#sheet').count()));chk('focus returned',await p.evaluate(()=>document.activeElement.id)==='lg-more');
await p.keyboard.press('Escape');await p.waitForTimeout(400);chk('esc closes log',!(await p.locator('.log').count()));
chk('focus to row',await p.evaluate(()=>document.activeElement.id));
// tab swipe in workout main should not work during live; on header strip it should
const mb=await p.locator('#main').boundingBox();
await p.mouse.move(mb.x+300,mb.y+400);await p.mouse.down();await p.mouse.move(mb.x+100,mb.y+402,{steps:8});await p.mouse.up();await p.waitForTimeout(300);
chk('main swipe ignored in live workout',await p.locator('#t-workout[aria-current=page]').count()===1);
const cb=await p.locator('.crow').boundingBox();
await p.mouse.move(cb.x+cb.width-60,cb.y+10);await p.mouse.down();await p.mouse.move(cb.x+40,cb.y+12,{steps:8});await p.mouse.up();await p.waitForTimeout(400);
chk('strip swipe → progress',await p.locator('#t-progress[aria-current=page]').count()===1);await s('progress');
await p.click('#t-overview');await s('overview');
await p.click('#t-workout');
await p.click('#w-more');await p.click('#m-ro');await p.waitForTimeout(400);await s('reorder');chk('reorder focus',await p.evaluate(()=>document.activeElement.id));
await p.click('#md-bp');chk('moved',(await p.locator('.xn').first().innerText())==='Pendlay Row');await p.click('#ro-done');
await p.click('#finish');await s('finish');chk('focus in finish',await p.evaluate(()=>document.activeElement.id));
// sheet drag-down close
const gb=await p.locator('.sgrip').boundingBox();await p.mouse.move(gb.x+gb.width/2,gb.y+8);await p.mouse.down();await p.mouse.move(gb.x+gb.width/2,gb.y+150,{steps:6});await p.mouse.move(gb.x+gb.width/2,gb.y+260,{steps:6});await p.mouse.up();await p.waitForTimeout(400);
chk('drag closes sheet',!(await p.locator('#sheet').count()));
await p.click('#finish');await p.click('#f-rm');await p.waitForTimeout(400);await s('done');chk('finished',(await p.locator('.done-screen').count())===1);
chk('focus again',await p.evaluate(()=>document.activeElement.id));
await p.click('#g-err');await s('err');
for(const [w,h,n] of [[320,568,'se'],[844,390,'land']]){await p.click('#g-reset');await p.click(`[data-size="${w}x${h}"]`);await p.waitForTimeout(300);await s(n);
 const ov=await p.evaluate(()=>{const sc=document.querySelector('.scroll');return sc.scrollWidth-sc.clientWidth});chk(n+' no h-overflow '+ov,ov<=0);}
// small text check
const small=await p.evaluate(()=>[...document.querySelectorAll('#app *')].filter(e=>e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<12).map(e=>e.textContent.trim().slice(0,20)));chk('no text <12px '+small.join('|'),small.length===0);
console.log(out.join('\n'));console.log('ERRORS',errs);await b.close();})();
