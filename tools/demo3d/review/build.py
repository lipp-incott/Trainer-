"""Builds the owner's review page: python3 tools/demo3d/review/build.py OUTDIR [--order /private/list.json]
OUTDIR gets index.html, player.js, data.json and packs/ (the motion files, equipment and pictures in the order they are needed). It is a page of its own, never part of the app.
Every movement carries the hashes an approval is pinned to, so a decision made on an older state is not taken over (apply.py). --order: a private ranking, used for the order only."""
import base64,contextlib,gzip,hashlib,io,json,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
import embed as E
@contextlib.contextmanager
def unconfirmed():
    """A name confirmed later belongs to its own decision and must not undo this one."""
    was=E.ALIAS['confirmed'];E.ALIAS['confirmed']=[]
    try:yield
    finally:E.ALIAS['confirmed']=was
def stamp(rows):
    """What one decision is about: files, words, numbers and identity of every exercise that uses the motion."""
    with unconfirmed():return hashlib.sha256(json.dumps([[E.seal(m),E.identity(m),*[E.seal(m,x) for x in m.get('mistakes',[])]] for m in rows]).encode()).hexdigest()[:20]
CARRY=json.loads((HERE/'carry.json').read_text(encoding='utf-8'))['movements']
def carried(m):
    """The entry of carry.json for a movement, only while the movement is exactly the replacement that was recorded, and everything outside "again" is what it was before (carry.py)."""
    import carry as K
    c=CARRY.get(m);g=groups().get(m)
    return c if c and g and c.get('to') and c.get('kept') and c['again'] and stamp(g)==c['to'] and K.kept(g,c['again'])==c['kept'] else None
def carry(r):
    """A decision made just before a movement got new mistakes: everything but those mistakes still counts, if both states are the recorded ones."""
    c=CARRY.get(r.get('m'))
    if not c or r.get('h')!=c['from'] or not carried(r['m']):return r
    r=json.loads(json.dumps(r));r['h']=c['to']
    for i in c['again']:(r.get('mi') or {}).pop(i,None);((r.get('seen') or {}).get('mi') or {}).pop(i,None)
    return r
def groups():
    G={}
    for m in E.C['motions']:G.setdefault(E.review_key(m),[]).append(m)
    return G
if __name__=='__main__':
    OUT=Path(sys.argv[1]).resolve();G=groups();A={(a['name'],a['variation']):a for a in json.loads((E.HERE/'approvals.json').read_text(encoding='utf-8'))['approved']}
    if E.ROOT in OUT.parents:sys.exit('Build it outside the repository')
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import functools,http.server,threading
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a):pass
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(E.ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as p: # the app itself says which picture it shows
        b=p.chromium.launch();pg=b.new_page();pg.route('https://**',lambda r:r.abort());pg.goto('http://127.0.0.1:%d/index.html'%srv.server_address[1]);pg.wait_for_timeout(1200)
        pics=pg.evaluate("L=>L.map(([n,v])=>xtFile(n,v))",[E.key(m) for m in E.C['motions']]);b.close()
    PIC={E.key(m):p for m,p in zip(E.C['motions'],pics)};order=list(G)
    S=None
    if '--small' in sys.argv: # a short page with only what is still open: {"title":…,"movements":[…],"questions":{motion:{k,question,why,answers}}}
        S=json.loads(Path(sys.argv[sys.argv.index('--small')+1]).read_text(encoding='utf-8'));order=S['movements']+list(S['questions'])
    elif '--order' in sys.argv:
        f=Path(sys.argv[sys.argv.index('--order')+1]).resolve()
        if E.ROOT in f.parents:sys.exit('The priority list is private: keep it outside the repository')
        rank={}
        for i,x in enumerate(json.loads(f.read_text())['rows']):rank.setdefault((E.exkey(x['target_name']),x['variation']),i)
        order.sort(key=lambda k:(min(rank.get((E.exkey(m['name']),m['variation']),9999) for m in G[k]),list(G).index(k)))
    look=list(E.FLAGS['look'])
    if not S:order.sort(key=lambda k:look.index(k) if k in look else len(look)) # the short list first
    shutil.rmtree(OUT,ignore_errors=True);(OUT/'packs').mkdir(parents=True);IX={};pack=[];n=0;size=0
    def flush(): # as text: not every host hands out binary files
        global pack,n,size
        if pack:(OUT/'packs'/('p%02d.txt'%n)).write_bytes(base64.b64encode(gzip.compress(b''.join(pack),6,mtime=0)));n+=1;pack=[];size=0
    def put(name,data):
        global size
        if name in IX:return
        if size and size+len(data)>1.6e6:flush()
        IX[name]=[n,size,len(data)];pack.append(data);size+=len(data)
    D=[]
    for k in order: # pictures first: the list needs them
        for m in G[k]:
            t=PIC[E.key(m)]
            if 't/'+t not in IX:
                im=io.BytesIO();Image.open(E.ROOT/f'media/thumbs/{t}.webp').convert('RGB').resize((320,320),Image.LANCZOS).save(im,'WEBP',quality=80);put('t/'+t,im.getvalue())
    flush();P=n
    for k in order:
        m0=G[k][0]
        for f in E.files(m0['motion'])[1]:
            r=f.relative_to(E.DIR).as_posix()
            if r!='player.js':put(r,f.read_bytes())
        rows=[]
        for m in G[k]:
            o,w=E.names(m,False);s,v=E.names(m);a=A.get(E.key(m))
            rows.append({'n':m['name'],'v':m['variation'],'l':E.label(m['name'],m['variation']),'also':m.get('also',[]),'names':s+v,'open':[[x,''] for x in o if not m['variation']]+[[x,m['variation']] for x in w],'t':PIC[E.key(m)],'ask':E.FLAGS['ask'].get('%s|%s'%E.key(m)),'done':bool(a),'doneMi':[x['id'] for x in (a or {}).get('mistakes',[])]})
        D.append({'m':k,**({'clip':m0['motion'],'tp':m0['timing']} if m0.get('timing') else {}),'h':stamp(G[k]),'mu':m0['muscles'],'mi':m0['mistakes'],'doubt':E.FLAGS['doubt'].get(k),'dm':E.FLAGS['doubtMistake'].get(k,{}),'rows':rows,**({'q':S['questions'][k]} if S and k in S['questions'] else {}),**({'look':E.FLAGS['look'].get(k,'')} if S or k in E.FLAGS['look'] else {}),**({'was':{x:CARRY[k][x] for x in('from','to','again')}} if carried(k) else {})})
    flush();(OUT/'data.json').write_text(json.dumps({'ix':IX,'thumbPacks':P,'body':E.SEX,'list':D,**({'small':1} if S else {})},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    shutil.copy(E.DIR/'player.js',OUT/'player.js');shutil.copy(E.DIR/'timing.js',OUT/'timing.js');shutil.copy(E.DIR/'LICENSES.txt',OUT/'LICENSES.txt');t=(HERE/'index.html').read_text(encoding='utf-8');(OUT/'index.html').write_text(t.replace('Exercise animation review',S['title']).replace('<h1>Review</h1>','<h1>'+S['title']+'</h1>') if S else t,encoding='utf-8')
    print(len(D),'movements,',sum(len(d['rows']) for d in D),'exercises,',sum(len(d['mi']) for d in D),'mistakes,',n,'packs,',sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file())//1000000,'MB')
