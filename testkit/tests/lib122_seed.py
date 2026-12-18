"""Shared seed data for the Library 1.2.2 suites (mocked, in-page; never touches a real account)."""
TC="()=>{window.LSH=()=>[...document.querySelectorAll('.sh')].at(-1);window.TC=()=>{if(typeof ensureOwn=='function')return ensureOwn();let c=db.clients.find(x=>x.id=='A');if(!c){c={id:'A',name:'Ann',goal:'',inj:'',bw:[],sessions:[],gd:3};db.clients.push(c)}return c}}"
# client A: three unspecified squat workouts (tagging) plus a few other lifts
SEEDJS="""()=>{const D=n=>ymd(new Date(Date.now()-n*864e5));const sl=(w,r,k)=>Array.from({length:k||3},()=>({w:String(w),r:String(r),d:true}));
const S=(id,d,rows)=>({id,date:D(d),name:'W',fin:true,ex:rows.map(([n,w,r,v])=>({n,s:'3',r:String(r),w:String(w),note:'',...(v?{v}:{}),sl:sl(w,r)}))});
const A={id:'A',name:'Ann',goal:'',inj:'',bw:[],gd:3,tm:[],ins:{},sessions:[S('a1',30,[['Squat',200,5]]),S('a2',20,[['Squat',205,5]]),S('a3',10,[['Squat',210,5]]),S('a4',5,[['Bench Press',100,5]])]};
db.clients=[A];db.tpl=[];pref.alias={};pref.fav=[];pref.arch=[];delete pref.exmig;delete pref.vtag;try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}sv();R()}"""
# a library update that can be applied and rolled back (old names -> merged names)
MIGJS="""()=>{const c=db.clients[0],D=n=>ymd(new Date(Date.now()-n*864e5)),sl=(w,r)=>Array.from({length:3},()=>({w:String(w),r:String(r),d:true}));
c.sessions=[{id:'m1',date:D(30),name:'W',fin:true,ex:[{n:'Hb Squat',s:'3',r:'5',w:'150',note:'heavy',sl:sl(150,5)},{n:'Squat Band',s:'3',r:'5',w:'100',sl:sl(100,5)},{n:'Pullup',s:'3',r:'5',w:'0',sl:sl(0,5)}]},
{id:'m2',date:D(20),name:'W',fin:true,ex:[{n:'Knee Raise',s:'3',r:'10',w:'0',sl:sl(0,10)},{n:'Squat',s:'3',r:'5',w:'200',v:'mystery',sl:sl(200,5)}]}];sv()}"""
# make the snapshot storage fail in one of several ways (and undo that)
FAILJS="""(mode)=>{if(!window.__ls)window.__ls={set:Storage.prototype.setItem,get:Storage.prototype.getItem};const S=window.__ls,sn=k=>String(k).indexOf('snaps')>=0;
Storage.prototype.setItem=function(k,v){if(sn(k)){if(mode=='throw'||mode=='gone')throw new DOMException('The quota has been exceeded.','QuotaExceededError');if(mode=='quota'&&String(v).length>1500)throw new DOMException('The quota has been exceeded.','QuotaExceededError');if(mode=='silent')return}return S.set.call(this,k,v)};
Storage.prototype.getItem=function(k){if(sn(k)){if(mode=='corrupt')return'{not json';if(mode=='gone')throw new DOMException('denied','SecurityError')}return S.get.call(this,k)}}"""
OKJS="()=>{if(window.__ls){Storage.prototype.setItem=window.__ls.set;Storage.prototype.getItem=window.__ls.get}}"
