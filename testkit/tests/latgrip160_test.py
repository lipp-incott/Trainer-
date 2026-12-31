"""1.6.0 Lat Pulldown: Neutral grip and Close grip are one variation, Close Grip (owner, 2026-12-29). Made-up data only, coach and client app.
Records keep the id they were saved with; the same records written once with neutral and once with close must give the same results everywhere."""
import sys,json,os,re
sys.argv=sys.argv[:1]
from p20_common import *
chk=Checks()
id0=lambda s:re.sub(r"(?<=[('#\"])c[0-9a-z]{6,9}(?=[)'\\\\])",'ID',s)  # chart ids are random
# every id of the seed that is [N] is written once as neutral and once as close
SEED="""N=>{const D=n=>ymd(new Date(Date.now()-n*864e5)),X=(n,w,v,o)=>({n,s:'2',r:'8',w:String(w),note:'',rpe:'',...(v?{v}:{}),sl:[{w:String(w),r:'8',d:true,rir:'2'},{w:String(w),r:'7',d:true}],...(o||{})});
const c={id:'A',name:'Client A',goal:'',inj:'',nt:'',bw:[],gd:3,own:window.PMODE?1:undefined,sessions:[]};const S=(i,ex)=>c.sessions.push({id:'s'+i,date:D(60-i*5),name:'W'+i,fin:true,ex});
S(0,[X('Lat Pulldown',100,N),X('Lat Pulldown Machine',90,'neutral')]);S(1,[X('Lat Pulldown',105,'close'),X('Lat Pulldown',150,'wide')]);S(2,[X('Lat Pulldown',110,N,{pv:'close'})]);S(3,[X('Lat Pulldown',108,'close',{pv:N}),X('Dumbbell Bench Press',60,'neutral')]);
S(4,[X('Lat Pulldown',115,N),X('Lat Pulldown Machine',95,'close')]);S(5,[X('Lat Pulldown',120,'close'),X('Lat Pulldown',90)]);S(6,[X('Lat Pulldown',118,N,{pv:N})]);
c.tm=[{id:'t1',n:'Lat Pulldown',v:N,w:160,d:D(30)},{id:'t2',n:'Lat Pulldown',v:'close',w:165,d:D(10)}];
c.prg={id:'pg',name:'P',start:D(5),days:[{id:'d1',name:'D',ex:[{id:'e1',n:'Lat Pulldown',v:N,s:'3',r:'8',w:'120'}]}]};
db.clients=[c];db.tpl=[];pref.fav=[];USN=null;MUC.clear();sv();R()}"""
OUT="""()=>{const c=db.clients[0],q=[];q.push(c.sessions.map(s=>sPRs(c,s)),prAll(c),anEx(c),pfAll(c).map(o=>[o.X.key,o.X.v,o.X.sess.map(x=>[x.d,x.e1]),o.X.tm&&o.X.tm.length,o.tr.st,o.rec.text]));
q.push(['Lat Pulldown','Lat Pulldown Machine','Dumbbell Bench Press'].map(n=>[hVars('A',n),exSeries(c,vsK(n,'close')).map(x=>[x.d,x.e1,x.vol])]));
q.push(c.sessions.map(s=>s.ex.map(e=>[vTag(e),xtFile(e.n,e.v),xth(e.n,e.v),pfTgt(c,s,e),typeof axPrev=='function'?axPrev(c,s,e):0,isPR(c,s,e),vChip(s.id,0,e)])));
q.push(vLast(c,'Lat Pulldown'),exV0('Lat Pulldown'),mus('Lat Pulldown'),(r=>{const m={};for(const k in r.m)m[k]=[r.m[k].st,r.m[k].d7];return m})(recEst(c)),pgSum(c.prg.days[0].ex[0]));exH('A','Lat Pulldown');q.push(exHV());exH('A','Lat Pulldown',c.sessions[6].ex[0].v);q.push(exHV());shClose();return JSON.stringify(q)}"""
RAW="()=>JSON.stringify([db.clients,db.tpl])"
def app(b,base,kind):
    P='K ' if kind=='coach' else 'C ';ctx,pg,errs=open_app(b,base,kind);ev=pg.evaluate
    chk(P+'V1 Lat Pulldown offers Wide grip, Close Grip and Underhand, no Neutral',ev("vOpts('Lat Pulldown')")==[['wide','Wide grip'],['close','Close Grip'],['underhand','Underhand']],ev("vOpts('Lat Pulldown')"))
    chk(P+'V2 Lat Pulldown Machine and Dumbbell Bench Press keep their own Neutral',ev("[vOpts('Lat Pulldown Machine').map(x=>x[1]),vLab('Dumbbell Bench Press','neutral'),vc('Lat Pulldown Machine','neutral'),vc('Dumbbell Bench Press','neutral')]")==[['Wide grip','Close grip','Neutral grip','Underhand'],'Neutral grip','neutral','neutral'],ev("[vOpts('Lat Pulldown Machine').map(x=>x[1]),vLab('Dumbbell Bench Press','neutral')]"))
    chk(P+'V3 the old name leads to Close Grip',ev("[norm('Neutral Grip Lat Pulldown'),exImpl('Neutral Grip Lat Pulldown'),norm('Close Grip Lat Pulldown'),exImpl('Close Grip Lat Pulldown'),vLab('Lat Pulldown','neutral')]")==['Lat Pulldown','close','Lat Pulldown','close','Close Grip'])
    ev(SEED,'neutral');raw=ev(RAW);a=id0(ev(OUT));same=ev(RAW)==raw
    chk(P+'D1 the saved records are not changed: every neutral id is still there',same and raw.count('"neutral"')==10,raw.count('"neutral"'))
    n0=7 if kind=='coach' else 9  # the client app's history sheet has always listed every variation (1.5.0 too)
    h=ev("()=>{const c=db.clients[0];return[hVars('A','Lat Pulldown'),hRows('A','Lat Pulldown','close').length,hRows('A','Lat Pulldown','neutral').length,exSeries(c,vsK('Lat Pulldown','close')).map(x=>x.top.w),pfExs(c,'Lat Pulldown','close').tm.length,hVars('A','Lat Pulldown Machine').sort()]}")
    chk(P+'D2 one Close Grip history holds all seven workouts and both tested maxes; the machine keeps two',h[0][0]=='close' and 'neutral' not in h[0] and h[1:]==[n0,n0,[100,105,110,108,115,120,118],2,['close','neutral']],h)
    p=ev("()=>{const c=db.clients[0];return c.sessions.map(s=>s.ex.filter(e=>e.n=='Lat Pulldown'&&e.pv!==undefined).map(e=>{const t=pfTgt(c,s,{...e,pt:{s:3,r:'8',w:100}});return[!!t.diff,/Prescribed/.test(vChip(s.id,0,e))]})).flat()}")
    chk(P+'D3 prescribed Neutral and done as Close (or the other way) is the same prescription',p==[[False,False]]*3,p)
    ev(SEED,'close');z=id0(ev(OUT));chk(P+'D4 history, records, trends, targets, pictures, muscles and heat map equal the same records written as Close Grip',id0(a)==id0(z),next(([a[max(0,i-80):i+80],z[max(0,i-80):i+80]] for i in range(min(len(a),len(z))) if a[i]!=z[i]),''))
    chk(P+'D5 those results are not empty and never show a Neutral Lat Pulldown',len(a)>5000 and 'Close Grip' in a,len(a))
    ev(SEED,'neutral')
    n=ev("()=>{const s=db.clients[0].sessions[6],e=s.ex[0];const o=vOpts(e.n).map(([i])=>[i,eV(e)==i]);return o}")
    chk(P+'E1 the variation list marks Close Grip for a record saved as neutral',n==[['wide',False],['close',True],['underhand',False]],n)
    if kind=='coach':
        t=ev("""()=>{const c=db.clients[0],mk=(v,ov,m)=>{const o={id:'z',date:td(),name:'n',note:'',ex:[{n:'Lat Pulldown',s:'1',r:'5',w:'50',v:ov,sl:[],...m}],cl:{}},s={id:'z',date:td(),name:'n',note:'',ex:[{n:'Lat Pulldown',s:'1',r:'5',w:'55',v,sl:[]}]};return imMerge(c,o,s,'other')};
          const tag={tg:'q.1'};return[mk('close','neutral',tag).r,mk('neutral','close',tag).r,mk('wide','neutral',tag).r,mk('neutral','neutral',tag).r]}""")
        chk('S1 sync code is as reviewed: a client correction with the other id on a record the coach tagged waits for review, the same id merges',t==['conflict','conflict','conflict','merged'],t)
        m=ev("""()=>{const c=db.clients[0];c.sessions.push({id:'old',date:ymd(new Date(Date.now()-864e5*90)),name:'o',fin:true,ex:[{n:'Neutral Grip Lat Pulldown',s:'1',r:'5',w:'70',sl:[{w:'70',r:'5',d:true}]},{n:'Neutral Grip Lat Pulldown',v:'neutral',s:'1',r:'5',w:'72',sl:[{w:'72',r:'5',d:true}]}]});USN=null;XCN.k=null;sv();
          const b=JSON.stringify(db),L=xcPlan().filter(r=>r.a=='Neutral Grip Lat Pulldown'),r=xcApply(L.map(x=>x.id)),n=hRows('A','Lat Pulldown','close').length,k=c.sessions.length?db.clients[0].sessions.find(s=>s.id=='old').ex.map(e=>[e.n,e.v]):0;const u=xcUndo();return[L.map(x=>[x.b,x.v,x.why||'',x.w]),r.ok,r.n,k,n,u.ok,u.miss,JSON.stringify(db)===b]}""")
        chk('S2 an old name still in the records goes to Close Grip through Review and merge, and undo restores it exactly',m==[[['Lat Pulldown','close','',2]],True,1,[['Lat Pulldown','close'],['Lat Pulldown','neutral']],9,True,0,True],m)
        w=ev("""()=>{pref.alias={...(pref.alias||{}),'Old Neutral PD':'Lat Pulldown'};pref.aliasMerge={...(pref.aliasMerge||{}),[exKey('Old Neutral PD')]:{to:'Lat Pulldown',v:'neutral',at:1}};USN=null;MUC.clear();const r=[norm('Old Neutral PD'),exImpl('Old Neutral PD')];delete pref.alias['Old Neutral PD'];delete pref.aliasMerge[exKey('Old Neutral PD')];return r}""")
        chk('S3 a merge made earlier into Neutral now leads to Close Grip',w==['Lat Pulldown','close'],w)
        ev(SEED,'neutral')
        i=ev("['Lat Pulldown neutral grip','Neutral Grip Lat Pulldown','close grip lat pulldown'].map(q=>{const m=piMatch(q);return m.ok?[m.ok.n,m.ok.v]:m.sug.map(x=>[x.n,x.v])[0]})")
        chk('S4 a program sheet that says neutral grip is matched to Close Grip',i==[['Lat Pulldown','close']]*3,i)
        b0=ev("()=>{const a=bkD(),d=JSON.parse(JSON.stringify(a));return JSON.stringify(d).split('\"neutral\"').length-1}")
        chk('S5 a backup contains the original ids',b0>=10,b0)
        f=ev("()=>['neutral grip lat pulldown','ng lat pulldown','close grip lat pulldown'].map(q=>{LQ=q;const r=libF()[0];LQ='';return r&&(r.n||r[0])})")
        chk('S6 a search for the old label finds Lat Pulldown first',f==['Lat Pulldown']*3,f)
    ev("()=>shClose()");o=ev("()=>{LN='Lat Pulldown';return libVarH('Lat Pulldown')}");import re;o=re.sub(r'aria-label="[^"]*"','',o);chk(P+'E2 the exercise page lists Close Grip once and no Neutral',o.count('Close Grip')==1 and 'eutral' not in o,o[:300])
    d=ev("()=>{return vOpts('Lat Pulldown').flatMap(o=>vWas('Lat Pulldown',o[0]))}");chk(P+'E3 Neutral grip cannot come back as a second label',d==['Neutral grip'],d)
    chk(P+'Z no script errors',not errs,errs[:3]);ctx.close()
srv,base=serve()
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    for k in('coach','coached'):app(b,base,k)
    b.close()
sys.exit(chk.done())
