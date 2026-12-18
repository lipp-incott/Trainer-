"""Run before every publish: python3 release_check.py <file> [<file> ...]
Fails if a file headed for the published artifact would leak client data or secrets."""
import re,sys
if len(sys.argv)<2:
    print('usage: python3 release_check.py <file> [<file> ...]  (no files given, nothing was checked)');sys.exit(2)
bad=0
for f in sys.argv[1:]:
    p=f.replace('\\','/')
    if re.search(r'(^|/)backups?/',p) or p.endswith(('.html.txt','.bak')):
        print('BLOCKED (backup files never go in a release):',f);bad+=1;continue
    s=open(f,encoding='utf-8',errors='ignore').read()
    for name,rx in [('hard-coded notes constant',r'const\s+RAW\s*='),
                    ('client name',r'(?<![A-Za-z0-9+/])Qian(?![A-Za-z0-9+/=])'),
                    ('service role / secret key',r'service_role|sb_secret_'),
                    ('non-placeholder email',r'(?<![A-Za-z0-9._-])(?!you@example\.com)[A-Za-z0-9._%+-]+@(?!example\.com)[A-Za-z0-9-]+\.(?:com|net|org|io)\b')]:
        m=re.search(rx,s)
        if m:
            print('FOUND',name,'in',f,'->',s[max(0,m.start()-30):m.end()+30].replace('\n',' '));bad+=1
print('release check:','FAILED' if bad else 'clean')
sys.exit(1 if bad else 0)
