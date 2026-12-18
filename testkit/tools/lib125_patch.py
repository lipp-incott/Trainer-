"""Library 1.2.5 patch (adds engine125.js after engine124.js). baseline124/index.html (Library 1.2.4 as delivered) -> app/index.html.
Rerun: cp baseline124/index.html app/index.html && python3 tools/lib125_patch.py && python3 tests/build_client_app.py"""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent
P=R/'app'/'index.html';s=P.read_text(encoding='utf-8')
if 'Library 1.2.5' in s:sys.exit('already patched')
def rep(old,new,n=1):
    global s
    c=s.count(old);assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:100]);s=s.replace(old,new)
rep("sbBoot();applyAlias();","/* Library 1.2.5 */\n"+(R/'tools'/'engine125.js').read_text(encoding='utf-8').strip()+"\nsbBoot();applyAlias();")
P.write_text(s,encoding='utf-8');print('patched',len(s))
