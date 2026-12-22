"""Builds the separate test version of the coach app: python tools/program-import/build_test_version.py <output folder>

Same code as index.html, with these differences and no others:
- no cloud: the Supabase address and key are removed, cloud sign-in shows a note instead;
- its own storage names (prefix "tltest:"), so it can never read or write the data of the real app; memory only if storage is blocked;
- a "TEST VERSION" mark, and one invented client when it is opened for the first time;
- the spreadsheet reader and engine are part of the page (some preview hosts do not allow loading them on demand)."""
import re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
if len(sys.argv)!=2:sys.exit(__doc__)
O=Path(sys.argv[1]);O.mkdir(parents=True,exist_ok=True)
s=(R/'index.html').read_text(encoding='utf-8')
def one(a,b):
    global s
    if s.count(a)!=1:sys.exit('expected exactly once, found %d: %s'%(s.count(a),a[:70]))
    s=s.replace(a,b)
SHIM="""<script>/* test version: separate storage, no cloud */
(()=>{let r=null;try{r=window.localStorage;r.setItem('tltest:?','1');r.removeItem('tltest:?')}catch(e){r=null}const P='tltest:',m={},ks=()=>r?Object.keys(r).filter(k=>k.startsWith(P)).map(k=>k.slice(P.length)):Object.keys(m);
const S={getItem:k=>r?r.getItem(P+k):k in m?m[k]:null,setItem:(k,v)=>{r?r.setItem(P+k,v):m[k]=String(v)},removeItem:k=>{r?r.removeItem(P+k):delete m[k]},clear:()=>ks().forEach(k=>S.removeItem(k)),key:i=>ks()[i]??null,get length(){return ks().length}};
Object.defineProperty(window,'localStorage',{value:S,configurable:true});
if(!S.getItem('trainerlog1')){S.setItem('trainerlog1',JSON.stringify({clients:[{id:'test1',name:'Test Client',goal:'',inj:'',nt:'',bw:[],sessions:[]}],tpl:[]}));S.setItem('tlp',JSON.stringify({s:'name',v:'list',mig1:1}))}})();</script>
"""
one('<title>Trainer Log</title>','<title>Trainer Log import test</title>'+SHIM)
s,n=re.subn(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="Test version of a personal trainer\'s workout log. Import a program spreadsheet, check and edit every week, assign it to a test client and recalculate weights. Dark phone app; nothing leaves the device.">',s,count=1)
if n!=1:sys.exit('search description not found')
s,n=re.subn(r"const SBU='https://[^']+',SBK='[^']+'","const SBU='',SBK=''",s)
if n!=1:sys.exit('cloud address not found')
s=s.replace('window.claude','window.__noHost').replace("typeof claude=='undefined'||!claude||!claude.use","true")
mod=lambda f,names:'<script type="module">\n'+(R/'tools/program-import'/f).read_text(encoding='utf-8')+'\n(window.__pi=window.__pi||{})["'+f+'"]={'+names+'};\n</script>\n'
for f in('engine.js','reader.js'):
    if '</script' in (R/'tools/program-import'/f).read_text(encoding='utf-8').lower():sys.exit(f+' cannot be placed inside the page')
one("m=await import(new URL(PIB+f+'?v=0.1.0',document.baseURI).href)","m=window.__pi[f];if(!m)throw 0")
i=s.rindex('</body>') if '</body>' in s else len(s)
s=s[:i]+mod('engine.js','interpretProgram,previewReferenceChange')+mod('reader.js','readProgramFile,parseCSV')+"""<script>
sbS=function(){sheet('Cloud sync',()=>'<div class="m" style="margin:0 2px">This is the test version. It has no cloud and cannot reach your real clients or programs.</div>')};
document.body.insertAdjacentHTML('beforeend','<div style="position:fixed;z-index:99999;top:calc(env(safe-area-inset-top,0px) + 2px);left:50%;transform:translateX(-50%);padding:2px 10px;border-radius:9px;background:#f5c451;color:#1a1300;font:700 11px/1.4 -apple-system,sans-serif;pointer-events:none">TEST VERSION</div>');
</script>
"""+s[i:]
for w in('supabase.co','sb_publishable','window.claude'):
    if w in s:sys.exit('still contains '+w)
(O/'index.html').write_text(s,encoding='utf-8');print('built',O/'index.html',len(s))
