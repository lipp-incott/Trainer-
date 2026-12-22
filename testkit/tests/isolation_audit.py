"""Static audit (no browser): the test files hold no real credentials, every browser test goes through the network guard,
and the only server any test names is the mocked Supabase host."""
import re,sys
from pathlib import Path
from paths import ROOT,HERE
from p20_common import Checks
chk=Checks()
PKG=HERE.parent;files=sorted(HERE.glob('*.py'))+sorted((PKG/'tools').glob('*'))
KNOWN='clcgjcjitukirxtwhpay.supabase.co';ALLOWED={'127.0.0.1','localhost',KNOWN,'fonts.googleapis.com','fonts.gstatic.com','www.w3.org','schemas.openxmlformats.org','example.com'}  # the last three are names in XML and examples, never fetched
txt={f:f.read_text(encoding='utf-8',errors='replace') for f in files if f.suffix in('.py','.js')}
chk('A1 no service-role / secret key anywhere in the tests or tools',not [f.name for f,t in txt.items() if re.search(r'service_role|sb_secret_|eyJ[A-Za-z0-9_-]{30,}\.[A-Za-z0-9_-]{20,}',t) and f.name not in('isolation_audit.py','release_check.py')],'')
pw=[f for f,t in txt.items() if f.suffix=='.py' and 'sync_playwright' in t and f.name not in('netguard.py','run_all.py','p20_common.py','paths.py')]
bad=[f.name for f in pw if not re.search(r'from paths import|from p20_common import|from p121_backend import|import p121_backend',txt[f])]
chk('A2 every test that opens a browser (%d files) imports a harness that installs the network guard'%len(pw),not bad,bad)
chk('A3 the harnesses install the guard',all('import netguard' in (HERE/n).read_text(encoding='utf-8') for n in('paths.py','p20_common.py')))
hosts={}
for f,t in txt.items():
    for h in re.findall(r"https?://([A-Za-z0-9.-]+)",t):hosts.setdefault(h.lower(),set()).add(f.name)
unk={h:sorted(v) for h,v in hosts.items() if h not in ALLOWED and not h.startswith('127.')}
chk('A4 the only hosts the tests or tools name are this computer and the mocked Supabase address (%s)'%', '.join(sorted(hosts)),not unk,unk)
sbf=[f for f,t in txt.items() if KNOWN in t and f.suffix=='.py' and f.name not in('isolation_audit.py','guard_selftest.py','netguard.py')]
nomock=[f.name for f in sbf if not re.search(r'\.route\(',txt[f]) and f.name not in('p20_common.py','p121_backend.py','paths.py')]
chk('A5 every test file that mentions the Supabase address (%d) registers a mock route for it'%len(sbf),not nomock,nomock)
app=(ROOT/'index.html').read_text(encoding='utf-8');key=re.findall(r"sb_publishable_[A-Za-z0-9_-]+",app)
chk('A6 the apps contain only the public (publishable) Supabase key, no secret or service key',len(set(key))==1 and 'service_role' not in app and 'sb_secret' not in app and not re.search(r'eyJ[A-Za-z0-9_-]{30,}\.eyJ',app),key)
chk('A7 the tests never ask for or store a password or database credential',not [f.name for f,t in txt.items() if re.search(r'DB_PASSWORD|postgres://|postgresql://',t) and f.name!='isolation_audit.py'])
sys.exit(chk.done())
