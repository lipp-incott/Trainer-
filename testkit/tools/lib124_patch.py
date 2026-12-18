"""Library 1.2.4 patch. baseline123/index.html (Library 1.2.3 as delivered) -> app/index.html.
Rerun: cp baseline123/index.html app/index.html && python3 tools/lib124_patch.py && python3 tests/build_client_app.py"""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent
P=R/'app'/'index.html';s=P.read_text(encoding='utf-8')
if 'Library 1.2.4' in s:sys.exit('already patched')
def rep(old,new,n=1):
    global s
    c=s.count(old);assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:100]);s=s.replace(old,new)
# sv() / svNow() now report whether the save was verified (write + read-back). Callers that ignore the result are unaffected.
rep("function svNow(){if(svTry()){try{if(!ready)localStorage.setItem('tl_dirty','1')}catch(e){}svOk()}else svFail();push()}",
    "function svNow(){const ok=svTry();if(ok){try{if(!ready)localStorage.setItem('tl_dirty','1')}catch(e){}svOk()}else svFail();push();return ok}")
rep("/* Library 1.2.3 */","/* Library 1.2.3 */",1)
rep("sbBoot();applyAlias();","/* Library 1.2.4 */\n"+(R/'tools'/'engine124.js').read_text(encoding='utf-8').strip()+"\nsbBoot();applyAlias();")
P.write_text(s,encoding='utf-8');print('patched',len(s))
