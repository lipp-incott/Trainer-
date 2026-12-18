"""Library 1.2.9 sections 3 + 5: muscle recovery engine and training-volume calculation (pure functions, no UI).

Appends one block before the start-up line. Reads only what it is given (one client's sessions) and the existing
exercise-to-muscle mapping mus(); writes nothing (no data, no preferences, no storage). UI lives in Thread 2's heatmap.

Interface (all results say estimate: true and carry RC_NOTE):
  rcRecovery(c, opt)   per-muscle estimated fatigue: status none|green|yellow|orange|red, ratio, last trained, hours to
                       green, trend, direct/indirect sets (7 days), contributing exercises; opt.now, opt.fb (soreness)
  rcVolume(c, opt)     per-muscle direct / indirect working sets, weighted sets, reps, tonnage, relative share;
                       opt.range 'current' | 7 | 14 | 30, opt.sid for 'current', opt.now
  rcHistory(c, key, opt) sessions that trained one muscle, newest first
  rcSets(c, opt)       the de-duplicated working-set list both use (for tests and the UI)
  RC_CFG / rcCfg()     parameters (half-lives, thresholds, effort factors); pref.rcCfg can override any of them
  RC_COLORS            gray/green/yellow/orange/red for the statuses

  python tools/lib129_recovery_patch.py index.html     then  python testkit/tests/build_client_app.py"""
import sys,shutil
from pathlib import Path
ANCHOR='\n/* Muscle map polygons from react-body-highlighter'   # agreed with Claude 2 (its block goes before hbInit();)
MARK='/* ===== Library 1.2.9: muscle recovery'
BLOCK=r"""
/* ===== Library 1.2.9: muscle recovery and training volume (estimates from logged training; pure, read-only) =====
   Model: every completed working set gives each muscle a load = involvement (mus(): main 1, secondary .5, minimal .25)
   x effort (RIR/RPE when logged, neutral otherwise) x intensity (set e1RM vs this client's best e1RM for the exercise,
   when weight is logged) x rep factor. Load fades with a per-muscle half-life. Fatigue / capacity -> status colour.
   Planned or unfinished sets, warm-ups and future dates never count. A session is counted once (by id). */
const RC_NOTE='Estimate from logged training only. It is not a measurement of recovery or training readiness.';
const RC_CFG={halfLife:{chest:48,delts:42,tri:36,bi:36,fore:30,lats:48,traps:42,lback:60,abs:30,quads:60,hams:60,glutes:60,calves:36},
 halfLifeDefault:48,capacity:8,thresholds:[.25,.5,.8],historyDays:28,
 effort:{rir0:1.15,rir1:1.1,rir2:1,rir3:.9,rir4:.8,none:1},intensity:{min:.6,max:1.1},
 reps:{low:3,high:30,outside:.75},sorenessBoost:.25,sorenessHours:72};
const RC_COLORS={none:'#9aa3ad',green:'#2fa86a',yellow:'#e8c22e',orange:'#ef8a2b',red:'#d9413b'};
function rcCfg(){const o=(typeof pref=='object'&&pref&&pref.rcCfg)||{};const c=JSON.parse(JSON.stringify(RC_CFG));for(const k in o){if(o[k]&&typeof o[k]=='object'&&!Array.isArray(o[k])&&c[k]&&typeof c[k]=='object'&&!Array.isArray(c[k]))Object.assign(c[k],o[k]);else c[k]=o[k]}return c}
function rcTime(s){if(s&&+s.t1)return+s.t1;const d=Date.parse((s&&s.date||'')+'T12:00:00');return isNaN(d)?null:d}
function rcRir(v){const t=String(v==null?'':v).trim();if(!t)return null;if(/^4\+$/.test(t))return 4;const n=parseFloat(t);if(isNaN(n))return null;return n<=5?Math.max(0,n):Math.max(0,10-n)} /* <=5 read as RIR, 6-10 as RPE */
function rcEff(r,C){if(r==null)return C.effort.none;return r<=0?C.effort.rir0:r<=1?C.effort.rir1:r<=2?C.effort.rir2:r<=3?C.effort.rir3:C.effort.rir4}
function rcSets(c,opt){opt=opt||{};const C=opt.cfg||rcCfg(),now=opt.now||Date.now(),M=opt.mus||mus,seen=new Set(),out=[];
 for(const s of(c&&c.sessions)||[]){if(!s||!s.id||seen.has(s.id))continue;seen.add(s.id);const t=rcTime(s);if(t==null||t>now+36e5)continue;
  (s.ex||[]).forEach((e,j)=>{if(!e||!e.n)return;let sets;
   if(e.sl&&e.sl.length)sets=e.sl.filter(x=>x&&x.d&&!x.wu).map(x=>({w:+x.w||0,r:parseInt(x.r)||0,rir:rcRir(x.rir!=null&&x.rir!==''?x.rir:e.rpe)}));
   else if(s.fin===false)sets=[];  /* old-style rows of an unfinished or planned workout */
   else{const n=Math.max(0,parseInt(e.s)||0),r=parseInt(e.r)||0,w=+e.w||0;sets=(n&&(r||w))?Array.from({length:Math.min(n,12)},()=>({w,r,rir:rcRir(e.rpe)})):[]}
   if(!sets.length)return;const m=M(e.n)||{};sets.forEach((x,k)=>out.push({sid:s.id,date:s.date,t,j,k,n:e.n,w:x.w,r:x.r,rir:x.rir,mus:m}))})}
 /* intensity vs this client's best estimated 1RM per exercise (weighted sets only) */
 const best={};out.forEach(x=>{if(x.w>0&&x.r>0){const e=x.w*(1+Math.min(x.r,30)/30);if(e>(best[x.n]||0))best[x.n]=e}});
 out.forEach(x=>{const e=x.w>0&&x.r>0?x.w*(1+Math.min(x.r,30)/30):0;x.int=e&&best[x.n]?Math.min(C.intensity.max,Math.max(C.intensity.min,e/best[x.n]*1.0)):1;
  x.rf=(x.r&&(x.r<C.reps.low||x.r>C.reps.high))?C.reps.outside:1;x.eff=rcEff(x.rir,C);x.load=x.eff*x.int*x.rf});
 return out}
function rcHl(k,C){return(C.halfLife&&C.halfLife[k])||C.halfLifeDefault}
function rcFat(sets,k,at,C){let f=0;for(const x of sets){const v=x.mus[k];if(!v||x.t>at)continue;f+=v*x.load*Math.pow(.5,(at-x.t)/36e5/rcHl(k,C))}return f}
function rcStatus(ratio,C){const T=C.thresholds;return ratio<T[0]?'green':ratio<T[1]?'yellow':ratio<T[2]?'orange':'red'}
function rcRecovery(c,opt){opt=opt||{};const C=opt.cfg||rcCfg(),now=opt.now||Date.now(),S=rcSets(c,{...opt,cfg:C,now}),keys=opt.keys||MORD,from=now-C.historyDays*864e5,wk=now-7*864e5,o={};
 for(const k of keys){const mine=S.filter(x=>x.mus[k]);const recent=mine.filter(x=>x.t>=from);const last=mine.reduce((a,x)=>!a||x.t>a.t?x:a,null);
  if(!recent.length){o[k]={status:'none',ratio:0,fatigue:0,last:last?last.date:null,hoursToGreen:0,trend:'steady',direct7:0,indirect7:0,contributors:[]};continue}
  let f=rcFat(recent,k,now,C);const fb=(opt.fb||[]).filter(x=>x&&x.muscle==k&&+x.t<=now&&now-+x.t<=C.sorenessHours*36e5).sort((a,b)=>b.t-a.t)[0];
  if(fb)f*=1+C.sorenessBoost*Math.max(0,Math.min(3,+fb.level||0));
  const ratio=f/C.capacity,status=rcStatus(ratio,C),f24=rcFat(recent,k,now-864e5,C);
  const hoursToGreen=ratio<C.thresholds[0]?0:Math.ceil(rcHl(k,C)*Math.log2(ratio/C.thresholds[0]));
  const trend=f>f24*1.05?'rising':f<f24*.95?'falling':'steady';
  const w7=recent.filter(x=>x.t>=wk),direct7=w7.filter(x=>x.mus[k]>=1).length,indirect7=w7.filter(x=>x.mus[k]<1).length;
  const cm={};recent.forEach(x=>{const id=x.sid+'|'+x.n;const a=cm[id]||(cm[id]={n:x.n,date:x.date,sid:x.sid,sets:0,role:x.mus[k]>=1?'direct':'indirect',load:0});a.sets++;a.load+=x.mus[k]*x.load*Math.pow(.5,(now-x.t)/36e5/rcHl(k,C))});
  const contributors=Object.values(cm).map(a=>({...a,load:Math.round(a.load*100)/100})).sort((a,b)=>b.load-a.load);
  o[k]={status,ratio:Math.round(ratio*100)/100,fatigue:Math.round(f*100)/100,last:last.date,hoursToGreen,trend,direct7,indirect7,contributors}}
 return{asOf:now,estimate:true,note:RC_NOTE,colors:RC_COLORS,muscles:o}}
function rcVolume(c,opt){opt=opt||{};const now=opt.now||Date.now(),rg=opt.range==null?7:opt.range,keys=opt.keys||MORD;let S=rcSets(c,{...opt,now});
 if(opt.from!=null||opt.to!=null){const tt=v=>typeof v=='string'?Date.parse(v+(v.length==10?'T00:00:00':'')):+v,f0=opt.from!=null?tt(opt.from):-Infinity,t0=opt.to!=null?(typeof opt.to=='string'&&opt.to.length==10?tt(opt.to)+864e5-1:tt(opt.to)):now;S=S.filter(x=>x.t>=f0&&x.t<=t0)}
 else if(rg==='current'){const sid=opt.sid||((c&&c.sessions||[]).filter(s=>s&&s.fin===false).map(s=>s.id).pop());S=sid?S.filter(x=>x.sid===sid):[]}
 else{const d=+rg;if(!(d>0))throw new Error('range must be current, 7, 14 or 30');S=S.filter(x=>x.t>=now-d*864e5)}
 const o={};keys.forEach(k=>o[k]={direct:0,indirect:0,sets:0,reps:0,tonnage:0});
 S.forEach(x=>{for(const k of keys){const v=x.mus[k];if(!v)continue;const a=o[k];if(v>=1)a.direct++;else a.indirect++;a.sets+=v;a.reps+=x.r*v;a.tonnage+=x.w*x.r*v}});
 const mx=Math.max(0,...keys.map(k=>o[k].sets));keys.forEach(k=>{const a=o[k];a.sets=Math.round(a.sets*100)/100;a.tonnage=Math.round(a.tonnage);a.rel=mx?Math.round(a.sets/mx*100)/100:0});
 return{range:opt.from!=null||opt.to!=null?'custom':rg,from:rg==='current'||opt.from!=null?opt.from||null:now-(+rg)*864e5,to:now,estimate:true,note:'Working sets: direct = main muscle, indirect = secondary or minimal. Volume is not recovery.',max:mx,muscles:o}}
function rcHistory(c,k,opt){opt=opt||{};const days=opt.days||28,now=opt.now||Date.now(),S=rcSets(c,{...opt,now}).filter(x=>x.mus[k]&&x.t>=now-days*864e5),g={};
 S.forEach(x=>{const a=g[x.sid]||(g[x.sid]={sid:x.sid,date:x.date,t:x.t,ex:{}});const e=a.ex[x.n]||(a.ex[x.n]={n:x.n,role:x.mus[k]>=1?'direct':'indirect',sets:0});e.sets++});
 return Object.values(g).sort((a,b)=>b.t-a.t).map(a=>({...a,ex:Object.values(a.ex)}))}
/* Adapter in the shape Claude 2's heatmap UI builds against (agreed 2026-12-18) */
const REC_P=RC_CFG,REC_ST={none:'none',green:'low',yellow:'mild',orange:'mod',red:'high'},REC_TR={rising:'up',falling:'down',steady:'flat'};
function recEst(c,now){const C=rcCfg(),r=rcRecovery(c,{now,cfg:C}),S=rcSets(c,{now:r.asOf,cfg:C}),m={};
 for(const k in r.muscles){const x=r.muscles[k],mine=S.filter(y=>y.mus[k]&&y.t>=r.asOf-C.historyDays*864e5),ce={},hs={};
  mine.forEach(y=>{const l=y.mus[k]*y.load*Math.pow(.5,(r.asOf-y.t)/36e5/rcHl(k,C));const a=ce[y.n]||(ce[y.n]={n:y.n,sets:0,direct:y.mus[k]>=1,last:y.date,l:0});a.sets++;a.l+=l;if(y.date>a.last)a.last=y.date;
   const h=hs[y.sid]||(hs[y.sid]={date:y.date,sid:y.sid,t:y.t,load:0});h.load+=l});
  m[k]={st:REC_ST[x.status],f:Math.min(1,Math.round(x.ratio*100)/100),last:x.last,d7:x.direct7,i7:x.indirect7,trend:REC_TR[x.trend],hoursToGreen:x.hoursToGreen,
   contrib:Object.values(ce).sort((a,b)=>b.l-a.l).map(({n,sets,direct,last})=>({n,sets,direct,last})),
   hist:Object.values(hs).sort((a,b)=>b.t-a.t).slice(0,10).map(h=>({date:h.date,sid:h.sid,load:Math.round(h.load*100)/100}))}}
 return{asOf:r.asOf,estimate:true,note:RC_NOTE,params:C,m}}
function volEst(c,o){o=o||{};const r=rcVolume(c,o.sid?{range:'current',sid:o.sid,now:o.now}:{from:o.from,to:o.to,range:o.from==null&&o.to==null?(o.range||7):undefined,now:o.now}),S=rcSets(c,{now:o.now||Date.now()}),m={};
 const inR=o.sid?(x=>x.sid===o.sid):(()=>{const tt=v=>typeof v=='string'?Date.parse(v+(v.length==10?'T00:00:00':'')):+v,f0=o.from!=null?tt(o.from):(r.from||-Infinity),t0=o.to!=null?(typeof o.to=='string'&&o.to.length==10?tt(o.to)+864e5-1:tt(o.to)):r.to;return x=>x.t>=f0&&x.t<=t0})();
 const T=S.filter(inR);
 for(const k in r.muscles){const a=r.muscles[k],ce={};T.forEach(x=>{const v=x.mus[k];if(!v)return;const e=ce[x.n]||(ce[x.n]={n:x.n,sets:0,direct:v>=1});e.sets++});
  m[k]={d:a.direct,i:a.indirect,pts:a.sets,contrib:Object.values(ce).sort((x,y)=>y.sets-x.sets)}}
 return{estimate:true,note:r.note,max:r.max,m}}
"""
def main():
    a=[x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a)!=1:raise SystemExit(__doc__)
    p=Path(a[0]);s=p.read_text(encoding='utf-8')
    if MARK in s:print('already applied, file unchanged');return
    if s.count(ANCHOR)!=1:raise SystemExit('start-up line not found exactly once; refusing')
    for f in['function mus(','const MORD=']:
        if s.count(f)!=1:raise SystemExit('missing '+f)
    shutil.copyfile(p,str(p)+'.bak-129rc')
    p.write_text(s.replace(ANCHOR,'\n'+BLOCK.strip('\n')+ANCHOR,1),encoding='utf-8',newline='');print('patched',p)
if __name__=='__main__':main()
