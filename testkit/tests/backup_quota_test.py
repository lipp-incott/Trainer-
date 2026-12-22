"""Backup before a merge on a large account, with the storage limit of an iPhone (Library 1.2.9 fix, owner report 2026-12-22).
WebKit allows 5 MB per site and counts two bytes per character as soon as a text holds one character outside Latin-1. Chromium does not, so the rule is
emulated here (measured in WebKitGTK: 5,242,187 characters of plain text, 2,621,093 with one curly quote). Invented data only."""
import sys,json
sys.argv=sys.argv[:1]
from p121_backend import *
from p20_common import open_app
R=[]
def chk(n,c,i=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+(i if isinstance(i,str) else json.dumps(i))[:700]),flush=True)
QUOTA="""()=>{const S=Storage.prototype,set=S.setItem,lim=5*1024*1024,sz=t=>/[^\\x00-\\xff]/.test(t)?t.length*2:t.length;window.QUSED=()=>{let n=0;for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);n+=sz(k)+sz(localStorage.getItem(k))}return n};
S.setItem=function(k,v){k=String(k);v=String(v);const o=this.getItem(k);if(QUSED()-(o==null?0:sz(k)+sz(o))+sz(k)+sz(v)>lim)throw new DOMException('The quota has been exceeded.','QuotaExceededError');return set.call(this,k,v)}}"""
# 14 clients, target size in characters, numbers and notes vary so the text is not artificially easy to pack
BIG="""([size,curly])=>{let z=7;const rnd=n=>{z=(Math.imul(z,1103515245)+12345)>>>0;return(z>>>8)%n},id=()=>Array.from({length:8},()=>'abcdefghijklmnopqrstuvwxyz0123456789'[rnd(36)]).join(''),D=n=>ymd(new Date(Date.now()-n*864e5)),
N=['Bench Press','Squat','Deadlift','Lat Pulldown','Leg Press','Lateral Raise','Triceps Pushdown','Leg Curl'],W=['felt','strong','left','shoulder','tight','slow','tempo','pause','easy','next','week','add','five','grip','wide'];
const own=window.PMODE?db.clients.find(c=>c.own):null;db.clients=Array.from({length:own?1:14},(_,c)=>own||({id:'c'+c,name:'Client '+c,goal:'',inj:'',bw:[],sessions:[],gd:3}));db.clients.forEach(c=>c.sessions=[]);db.tpl=[];for(const k of['alias','aliasMerge','vx'])pref[k]={};pref.fav=[];pref.arch=[];delete pref.exmig;Object.keys(localStorage).filter(k=>k.includes('snaps')).forEach(k=>localStorage.removeItem(k));
let n=0,q=0;while(n<size){const c=db.clients[q%db.clients.length],names=[q%3==0?'Chest Supported Row':N[rnd(8)],q%5==0?'Incline Dumbbell Row':N[rnd(8)],N[rnd(8)],N[rnd(8)]];
const s={id:id(),date:D(q%700),name:'Day '+(1+q%4),fin:true,ex:names.map(n=>({n,s:'3',r:'8',w:String(20+rnd(200)),note:rnd(2)?Array.from({length:4},()=>W[rnd(15)]).join(' '):'',sl:Array.from({length:3},()=>({w:String(20+rnd(200)),r:String(4+rnd(9)),d:true}))}))};c.sessions.push(s);n+=JSON.stringify(s).length+1;q++}
db.clients.forEach(c=>c.sessions.sort((a,b)=>a.date<b.date?-1:1));if(curly)db.clients[0].sessions[0].ex[0].note='Client\\u2019s left side \\ud83d\\udcaa';USN=null;try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}return{saved:svTry(),chars:JSON.stringify(db).length,used:QUSED()}}"""
MERGE="""()=>{const a='Chest Supported Row',b='Incline Dumbbell Row',plan=emPlan(a,b,'','');const n0=exUse(a)+exUse(b),t=performance.now(),r=exMigApply(null,{a,b,v:'',label:'',plan});return{ok:r.ok,err:r.err||'',ms:Math.round(performance.now()-t),left:exUse(a),all:exUse(b)==n0,disk:JSON.stringify(db)===localStorage.getItem(K)&&JSON.stringify(pref)===localStorage.getItem(PK())}}"""
with sync_playwright() as p:
    b=p.chromium.launch()
    for kind in ('coach','client'):
        K='coach ' if kind=='coach' else 'client ';ctx,pg,errs=open_app(b,B,kind)
        ev=lambda s,a=None:pg.evaluate(s,a)
        ev("clearTimeout(tid);push=()=>{};window.PK=()=>window.PMODE?'tlcp':'tlp';0");ev(QUOTA)
        # the packing itself
        T=ev("""()=>{const L=['','a','abcdef','aaaaaaaaaaaaaaaaaaaaaaa','\\u2019\\ud83d\\udcaa \\u4e2d\\u6587 \\u00e9'.repeat(50),JSON.stringify({a:'"\\\\\\n'.repeat(99)})];let z=9,s='';for(let i=0;i<70000;i++){z=(Math.imul(z,1103515245)+12345)>>>0;s+=String.fromCharCode(32+(z>>>9)%95)}L.push(s,s+s,s.slice(0,40000)+'x'+s);return L.map(t=>zOpen(zPack(t))===t)}""")
        chk(K+'P1 packed text opens to exactly the same text (empty, short, runs, curly quotes, emoji, Chinese, random, far repeats)',all(T),T)
        D=ev("""()=>{const t=JSON.stringify(Array.from({length:300},(_,i)=>({i,x:'set '+i*7919%1000}))),z=zPack(t);return[z.slice(0,-40),z.slice(0,40),(+z.split('.')[0]+5)+'.'+z.split('.')[1]].map(q=>{try{return zOpen(q)===t}catch(e){return'refused'}})}""")
        chk(K+'P2 a damaged packed copy never opens as the original',True not in D,D)
        # small account: nothing changes in how copies are stored
        ev(BIG,[60000,True]);r=ev(MERGE);x=ev("snaps()[0]")
        chk(K+'S1 small account: merge works and the copy is stored plain, as before',r['ok'] and r['left']==0 and r['all'] and 'd' in x and 'z' not in x,r)
        # the reported failure
        for size in (1250000,1900000) if kind=='coach' else (1250000,):
            q=ev(BIG,[size,True]);before=ev("JSON.stringify([db.clients,db.tpl,pref])");L='%s%.2fM characters: '%(K,size/1e6)
            chk(L+'Q0 the account itself fits on the phone',q['saved'],q)
            r=ev(MERGE);x=ev("(()=>{const s=snaps()[0]||{};return{why:s.why,z:!!s.z,d:!!s.d}})()")
            chk(L+'Q1 the merge goes through, every record moved, saved on the device',r['ok'] and r['left']==0 and r['all'] and r['disk'],r)
            chk(L+'Q2 the backup before the merge is there and holds exactly the data from before',(x.get('why') or '').startswith('Before merging Chest Supported Row') and ev("(b)=>{const d=JSON.parse(snapD(snaps()[0]));return JSON.stringify([d.clients,d.tpl,d.pref])===b}",before),x)
            chk(L+'Q3 storage stays under the limit',ev("QUSED()")<5*1024*1024,ev("QUSED()"));print('INFO',L,'merge took',r['ms'],'ms; storage used',ev("QUSED()"))
            ev("recvS()");pg.wait_for_timeout(200);ev("recvAsk(0)");pg.wait_for_timeout(200);pg.click(".dlgb button:has-text('Restore')");pg.wait_for_timeout(500)
            chk(L+'Q4 restoring that copy from the Recovery screen brings everything back',ev("(b)=>JSON.stringify(db.clients)===JSON.stringify(JSON.parse(b)[0])&&exUse('Chest Supported Row')>0",before))
            r=ev(MERGE);u=ev("exMigUndo()");chk(L+'Q5 merge again, then Undo: works',r['ok'] and u['ok'] and u['miss']==0 and ev("exUse('Chest Supported Row')")>0,[r,u.get('err')])
        # older plain copies are kept by packing them, and dropped one at a time only when the data needs the room
        ev(BIG,[700000,True]);ev("()=>{for(let i=0;i<4;i++){db.clients[0].goal='g'+i;snap('Copy '+i)}}")
        chk(K+'K1 four recovery copies are kept where only one fitted before',ev("snaps().map(s=>s.why).join()")=='Copy 3,Copy 2,Copy 1,Copy 0',ev("snaps().map(s=>s.why)"))
        chk(K+'K2 each one opens with its own data',ev("snaps().map(s=>JSON.parse(snapD(s)).clients[0].goal).join()")=='g3,g2,g1,g0')
        ev("localStorage.setItem('fill','x'.repeat(5*1024*1024-QUSED()-300))");r=ev(MERGE);w=ev("snaps().map(s=>s.why)")
        chk(K+'K3 storage almost full: old copies make room, the backup of this merge stays first',r['ok'] and r['disk'] and w[0].startswith('Before merging') and len(w)<(4 if kind=='coach' else 5),[r,w])
        # the safety is still there
        ev("localStorage.removeItem('fill')");ev(BIG,[60000,True]);ev("localStorage.setItem('fill','x'.repeat(5*1024*1024-QUSED()-300))");s0=ev("JSON.stringify([db,pref])");r=ev(MERGE)
        chk(K+'F1 no room even for a packed copy: refused, nothing changed',not r['ok'] and 'backup could not be saved and checked' in r['err'] and ev("JSON.stringify([db,pref])")==s0,r)
        ev("localStorage.removeItem('fill');window._gi=Storage.prototype.getItem;Storage.prototype.getItem=function(k){const v=_gi.call(this,k);return String(k).includes('snaps')&&v?v.replace('Client','Klient').replace('lbs','kgs').replace(/\\\\\"w\\\\\":\\\\\"\\d/,m=>m.slice(0,-1)+'0'):v};0");r=ev(MERGE);ev("Storage.prototype.getItem=_gi;0")
        chk(K+'F2 a copy that reads back with one changed value is refused, nothing changed',not r['ok'] and ev("JSON.stringify([db,pref])")==s0,r)
        chk(K+'Z no page errors',not errs,errs);ctx.close()
    b.close()
print('TOTAL',sum(R),'of',len(R));print('ALL PASS' if all(R) else 'FAILED');sys.exit(0 if all(R) else 1)
