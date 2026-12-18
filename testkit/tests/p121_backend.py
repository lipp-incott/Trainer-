from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,datetime
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
import os as _os;_P=int(_os.environ.get('TL_PORT','8791'))
srv=http.server.ThreadingHTTPServer(('127.0.0.1',_P),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:%d/'%_P
def b64(d):return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
class M:
    users={};pws={};coach=set();links={};store={};progs=[];rows=[];calls=[];norpc=False;logs={};marks=[];lock=set();nolog=False;mw={};toks={};n=0;solo_calls=0;cs={}
def sess(email):
    uid=M.users.setdefault(email,'uid-%d'%(len(M.users)+1));M.store.setdefault(uid,{})
    return {'access_token':'h.'+b64({'sub':uid,'email':email,'exp':int(time.time())+3600})+'.s','refresh_token':'rt'+email,'expires_in':3600,'user':{'id':uid,'email':email}}
def uid_of(h):
    a=h.get('authorization','')
    if not a.startswith('Bearer h.'):return None
    p=a[7:].split('.')[1];p+='='*(-len(p)%4);return json.loads(base64.urlsafe_b64decode(p))['sub']
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
def visible(me,link_id):
    l=next((x for x in M.links.values() if x['id']==link_id),None);return l and (l['coach']==me or (l['auth']==me and l['status']=='active'))
def handler(route,req):
    u=urlparse(req.url);m=req.method;h={k.lower():v for k,v in req.headers.items()};p=u.path;q=parse_qs(u.query)
    if m=='OPTIONS':return route.fulfill(status=204,headers=CORS)
    J=lambda st,o:route.fulfill(status=st,headers={**CORS,'content-type':'application/json'},body=json.dumps(o))
    if p=='/auth/v1/token' and q.get('grant_type')==['password']:
        b=json.loads(req.post_data);return J(200,sess(b['email'])) if M.pws.get(b['email'])==b['password'] else J(400,{'error_description':'Invalid login credentials'})
    if p=='/auth/v1/token':return J(400,{'error_description':'Invalid Refresh Token'})
    me=uid_of(h)
    if p.startswith('/rest/v1/') and not me:return J(401,{'message':'JWT expired'})
    if p=='/rest/v1/tl_docs':
        st=M.store[me]
        if m=='GET':return J(200,[{'kind':k[0],'id':k[1],'data':v} for k,v in st.items()])
        if m=='POST':b=json.loads(req.post_data);st[(b['kind'],b['id'])]=b['data'];return route.fulfill(status=201,headers=CORS,body='')
        return route.fulfill(status=204,headers=CORS)
    if p=='/rest/v1/client_links':
        rows=[x for x in M.links.values() if x['coach']==me or x['auth']==me]
        if 'auth_user_id' in q:rows=[x for x in rows if x['auth']==q['auth_user_id'][0][3:]]
        if 'local_client_id' in q:rows=[x for x in rows if x['local']==q['local_client_id'][0][3:]]
        return J(200,[{'coach_id':x['coach'],'id':x['id'],'local_client_id':x['local'],'display_name':x['name'],'status':x['status'],'auth_user_id':x['auth']} for x in rows])
    if p=='/rest/v1/published_programs':
        cid=q['client_id'][0][3:]
        if not visible(me,cid):return J(200,[])
        r=[x for x in M.progs if x['client_id']==cid and x['is_active']];r.sort(key=lambda x:-x['version']);return J(200,r[:1])
    if p=='/rest/v1/prescribed_workouts':
        cid=q['client_id'][0][3:]
        if not visible(me,cid):return J(200,[])
        return J(200,[x for x in M.rows if x['client_id']==cid and not x['superseded']])
    if p=='/rest/v1/workout_logs':
        if m=='GET':
            # Library 1.2.7: the revision columns exist only when a test sets M.revdb (simulates lib127_revision_guard.sql applied)
            if 'rev' in q.get('select',[''])[0].split(',') and not getattr(M,'revdb',0):return J(400,{'code':'42703','message':'column workout_logs.rev does not exist'})
            cid=q.get('client_id',[None])[0];cid=cid[3:] if cid else None
            out=[]
            for (c,i),r in M.logs.items():
                if cid and c!=cid:continue
                if not visible(me,c):continue
                if 'status' in q and r['status']!=q['status'][0][3:]:continue
                if 'id' in q and r['id']!=q['id'][0][3:]:continue
                if 'imported_rev' in q and str(r.get('imported_rev'))!=q['imported_rev'][0][3:]:continue
                if getattr(M,'rrfail',0) and 'id' in q:return route.abort('connectionfailed')
                out.append({**r,'rev':r.get('rev',1),'imported_rev':r.get('imported_rev')} if getattr(M,'revdb',0) else {k:v for k,v in r.items() if k not in('rev','imported_rev')})
            return J(200,out)
        if m=='POST':
            if M.nolog:return route.abort('connectionfailed')
            bb=json.loads(req.post_data);bb=bb if isinstance(bb,list) else [bb]
            for b in bb:
                l=next((x for x in M.links.values() if x['id']==b['client_id']),None)
                if not l or l['auth']!=me or l['status']!='active' or (b['client_id'],b['id']) in M.lock:return J(403,{'message':'new row violates row-level security policy'})
            for b in bb:
                k=(b['client_id'],b['id']);old=M.logs.get(k);now=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')
                r=dict(b);r['updated_at']=now;r['finished_at']=(old or {}).get('finished_at') or (now if b['status']=='finished' else None);r['imported_at']=(old or {}).get('imported_at')
                r['rev']=((old or {}).get('rev',0))+1;r['imported_rev']=(old or {}).get('imported_rev')
                M.logs[k]=r
            return route.fulfill(status=201,headers=CORS,body='')
    if p=='/rest/v1/rpc/mark_log_imported_rev':
        # Library 1.2.7 integer compare-and-set; exists only when M.revdb is set and M.norevfn is not
        if not getattr(M,'revdb',0) or getattr(M,'norevfn',0):return J(404,{'code':'PGRST202','message':'Could not find the function public.mark_log_imported_rev(p_client_id, p_log_id, p_seen_rev) in the schema cache'})
        b=json.loads(req.post_data);k=(b['p_client_id'],b['p_log_id']);M.marks.append(k);M.bodies=getattr(M,'bodies',[]);M.bodies.append(b);M.revcalls=getattr(M,'revcalls',0)+1
        if getattr(M,'failmark',0):return J(500,{'message':'simulated cloud failure'})
        race=getattr(M,'race',{}).pop(k[1],None)
        if race:race(M.logs[k])
        if k not in M.logs or M.logs[k]['status']!='finished':return J(400,{'message':'log not found or not finished'})
        if M.logs[k].get('rev',1)==b['p_seen_rev']:
            M.logs[k]['imported_rev']=M.logs[k].get('rev',1);M.logs[k]['imported_at']=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z');return J(200,True)
        return J(200,False)
    if p=='/rest/v1/rpc/mark_log_imported':
        b=json.loads(req.post_data);k=(b['p_client_id'],b['p_log_id'])
        if 'p_seen_updated_at' in b:
            # the PROPOSED revision-safe overload; exists only when a test sets M.cas (simulates the SQL being applied)
            if not getattr(M,'cas',1):return J(404,{'code':'PGRST202','message':'Could not find the function public.mark_log_imported(p_client_id, p_log_id, p_seen_updated_at) in the schema cache'})
            M.marks.append(k);M.bodies=getattr(M,'bodies',[]);M.bodies.append(b)
            if getattr(M,'failmark',0):return J(500,{'message':'simulated cloud failure'})
            race=getattr(M,'race',{}).pop(k[1],None)
            if race:race(M.logs[k])
            if k in M.logs and M.logs[k]['updated_at']==b['p_seen_updated_at']:
                M.logs[k]['imported_at']=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z');M.logs[k]['imported_rev']=M.logs[k].get('rev',1);return J(200,True)
            return J(200,False)
        if getattr(M,'legdeny',0):M.legacy=getattr(M,'legacy',0)+1;return J(403,{'code':'42501','message':'permission denied for function mark_log_imported'})   # Library 1.2.7 database: retired
        M.marks.append(k);M.legacy=getattr(M,'legacy',0)+1   # the pre-1.2.6 two-argument function: Library 1.2.6 must never call it
        if getattr(M,'failmark',0):return J(500,{'message':'simulated cloud failure'})
        race=getattr(M,'race',{}).pop(k[1],None)
        if race and k in M.logs:race(M.logs[k])   # a client update that lands after the coach fetched but before the server stamps imported_at
        if k in M.logs:M.logs[k]['imported_at']=(datetime.datetime.now(datetime.UTC)+datetime.timedelta(milliseconds=5)).isoformat().replace('+00:00','Z')
        return J(200,None)
    if p=='/rest/v1/my_workouts':
        if m=='GET':
            cid=q['client_id'][0][3:]
            return J(200,[{'id':r['id'],'data':r['data']} for (c,i),r in M.mw.items() if c==cid and visible(me,c) and not r['deleted']])
        if m=='POST':
            b=json.loads(req.post_data);l=next((x for x in M.links.values() if x['id']==b['client_id']),None)
            if not l or l['auth']!=me or l['status']!='active':return J(403,{'message':'new row violates row-level security policy'})
            M.mw[(b['client_id'],b['id'])]=b;return route.fulfill(status=201,headers=CORS,body='')
    if p=='/rest/v1/rpc/create_solo_invite':
        if me not in M.coach:return J(400,{'message':'coach only'})
        M.solo_calls+=1;M.n+=1;lid_='S%d'%M.n;M.links['s'+lid_]={'id':lid_,'coach':None,'local':None,'name':json.loads(req.post_data)['p_label'] or 'there','auth':None,'status':'invited'};t='tok%d'%M.n;M.toks[t]=lid_;return J(200,t)
    if p=='/rest/v1/rpc/redeem_invite':
        t=json.loads(req.post_data)['p_token'];lk=M.toks.get(t)
        if not lk:return J(400,{'message':'invalid or expired invite'})
        tl=next(x for x in M.links.values() if x['id']==lk);mine=next((x for x in M.links.values() if x['auth']==me),None)
        if mine:
            if mine['coach'] is None and tl['coach'] is not None and mine['id']!=tl['id']:
                for k in [k for k in M.logs if k[0]==mine['id']]:
                    r=M.logs.pop(k);r['client_id']=tl['id'];M.logs[(tl['id'],k[1])]=r
                for k in [k for k in M.mw if k[0]==mine['id']]:
                    r=M.mw.pop(k);r['client_id']=tl['id'];M.mw[(tl['id'],k[1])]=r
                for kk in [kk for kk,v in M.links.items() if v is mine]:del M.links[kk]
                tl['auth']=me;tl['status']='active';del M.toks[t];return J(200,tl['id'])
            return J(400,{'message':'this account is already linked'})
        tl['auth']=me;tl['status']='active';del M.toks[t];return J(200,tl['id'])
    if p=='/rest/v1/client_state':
        if m=='GET':
            return J(200,[{'client_id':k,'data':v['data'],'updated_at':v['updated_at']} for k,v in M.cs.items() if visible(me,k)])
        if m=='POST':
            b=json.loads(req.post_data);l=next((x for x in M.links.values() if x['id']==b['client_id']),None)
            if not l or l['auth']!=me or l['status']!='active':return J(403,{'message':'new row violates row-level security policy'})
            M.cs[b['client_id']]={'data':b['data'],'updated_at':datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')};return route.fulfill(status=201,headers=CORS,body='')
    if p=='/rest/v1/rpc/publish_program' or p=='/rest/v1/rpc/unpublish_program':
        if M.norpc:return J(404,{'message':'Could not find the function public.publish_program in the schema cache'})
        b=json.loads(req.post_data)
        if me not in M.coach:return J(400,{'message':'coach only'})
        l=next((x for x in M.links.values() if x['coach']==me and x['local']==b['p_local_client_id']),None)
        if not l:return J(400,{'message':'this client has not been invited yet'})
        cid=l['id']
        if p.endswith('unpublish_program'):
            for x in M.progs:
                if x['client_id']==cid:x['is_active']=False
            n=0
            for r in M.rows:
                if r['client_id']==cid and not r['superseded']:r['superseded']=True;n+=1
            return J(200,{'removed':n})
        M.calls.append(b)
        ver=max([x['version'] for x in M.progs if x['client_id']==cid]+[0])+1
        for x in M.progs:
            if x['client_id']==cid:x['is_active']=False
        M.progs.append({'client_id':cid,'name':b['p_name'],'version':ver,'start_date':b['p_start'],'summary':b['p_summary'],'is_active':True,'created_at':'2026-12-14T20:00:00Z'})
        new=same=0;keys=[]
        for it in b['p_items']:
            keys.append(it['key'])
            cur=next((r for r in M.rows if r['client_id']==cid and r['key']==it['key'] and not r['superseded']),None)
            if cur and cur['exercises']==it['exercises'] and cur['week']==it['week'] and cur['day_name']==it['day_name'] and cur['planned_date']==it['planned_date']:same+=1
            else:
                kv=max([r['version'] for r in M.rows if r['client_id']==cid and r['key']==it['key']]+[0])+1
                if cur:cur['superseded']=True
                M.rows.append({'client_id':cid,'key':it['key'],'version':kv,'week':it['week'],'day_name':it['day_name'],'planned_date':it['planned_date'],'exercises':it['exercises'],'superseded':False});new+=1
        gone=0
        for r in M.rows:
            if r['client_id']==cid and not r['superseded'] and r['key'] not in keys:r['superseded']=True;gone+=1
        return J(200,{'version':ver,'changed':new,'unchanged':same,'removed':gone})
    return J(404,{})
res=[];ok=True
res=[];ok=True
