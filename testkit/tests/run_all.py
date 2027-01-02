"""Runs the packaged checks one after another (Windows, macOS and Linux) and writes plain-text and JSON results.

  python tests/run_all.py                    every suite (about 20-25 minutes)
  python tests/run_all.py core_test p2pub_test      only those suites (names need the _test suffix where they have one)
  python tests/run_all.py --list             list suite names and expected counts
  options: --out DIR   --no-count-check   --write-expected   --timeout SECONDS

Results go to <package>/results/ (summary.txt, failures.txt, results.json, raw/<suite>.txt, guard.jsonl).
Exit code 0 only when every suite passed, every count matched tests/expected_counts.json and no request ever left this computer.
Every test uses mocked data in a throw-away browser profile and a network guard (netguard.py) that blocks anything not on 127.0.0.1."""
import subprocess,sys,re,json,time,hashlib,os,platform,shutil
from pathlib import Path
from paths import ROOT,HERE
try:sys.stdout.reconfigure(encoding='utf-8',errors='replace')
except Exception:pass
PKG=HERE.parent
SUITES=[('setrow151_test','1.5.1 set rows with real touch: tap, hold, scroll, typing, quick completion in any order, same buttons, same result as a redraw; coach and client apps'),
('hero160_test','1.6.0 the 3D figure as the one demonstration of the exercise page, in place: loading, pausing, variations, failure, exceptions, open workout; coach and client'),
('approve160_test','1.6.0 an approval is pinned to the displayed name and the instructions: renames, changed wording, old lists, and the carry-over from the earlier kind'),
('upgrade160_test','1.6.0 hand-made matches of exercises survive the update from the real 1.5.1 apps: permanent ids, interruption, rollback, doubt, deleting, backups, cloud sync, client app'),
('names160_test','1.6.0 the owner\'s own exercise names in the library (D-057): ids, muscles, steps, pictures, 3D only when approved, own exercises and logs untouched; both apps'),
('review3d160_test','1.6.0 owner review page: watch, approve, reject, correct, batch, resume, offline; apply.py takes over only what was watched and approved'),
('bulk3d160_test','1.6.0 bulk import of 3D demonstrations: exact pairs, review queue, approvals untouched, private ranking, thumbnails from motions, both apps'),
('retime3d160_test','1.6.0 paused, tempo and hold versions: own review, right phase lengths, base motion unchanged; coach and client apps'),
('thumb3d160_test','1.6.0 thumbnails that open the 3D demonstration: Library, workouts, picker, programs; approved only; progress, selection, scroll and values stay; every way out frees the renderer; coach and client apps'),
('latgrip160_test','1.6.0 Lat Pulldown: Neutral and Close grip are one variation, records unchanged, same results; coach and client apps'),
('demo3d160_test','1.6.0 3D exercise demonstrations: approvals bound to files and metadata, loading races, cleanup, exact exercise and variation, real touch rotation and zoom, playback, muscles, failures, memory; coach and client apps'),
 ('isolation_audit','Static audit: no real credentials, every test goes through the network guard, only mocked hosts'),('guard_selftest','Network guard blocks unmocked Supabase and other hosts'),
 ('thumbs146_test','1.4.6 exercise thumbnails: mapping, variations, fallback, renames win, every screen, nothing stored; coach and client apps'),
 ('consolidation144_test','1.4.4 exercise consolidation: owner list, variations, counts before and after, backup, failed saves, undo, removed names; coach and client apps'),
 ('onboarding150_test','1.5.0 first steps: new and established accounts, several devices, account switching, first-set question in all four answers, both tours, storage failures; coach and client apps'),
 ('search150_test','1.5.0 smart exercise search: the 50 acceptance cases, every search surface, variations, filters, index after changes, nothing stored, speed; coach and client apps'),
 ('search149_test','1.4.9 exercise search: filter button, sheet, chips, review, room above the keyboard, swipe down; selection kept; coach and client apps'),
 ('holds147_test','1.4.7 isometric holds: seconds never read as reps in totals, records, charts and recovery; merge, undo, logging, tagging; coach and client apps'),
 ('libvar143_test','1.4.3 variations in the Exercise Library: count, search, view, add, restart, workout picker, history unchanged; coach and client apps'),
 ('hotfix142_test','1.4.2 UI hotfix: one rest-timer switch, exercise search for Strength progression, keyboard and row selection, menu density; coach and client apps'),
 ('nav141_test','1.4.1 bottom bar stays anchored: scrolling, past the end, sheets, redraws, sizes; coach and client apps'),
 ('data_safety_test','Personal profile and sync safety (PR 34): two profiles, first sign-in, pending changes, deletions on purpose only, storage full, account switch, two tabs, storage failures, honest sync status, both apps'),('axis140_test','Library 1.4.0 Axis: coach tabs, client workspace bar, Pause and Resume, logging on the workout page, multi-exercise picker, client isolation, widths'),('axis140_fixes_test','Library 1.4.0 Axis review corrections: rest timer and RIR per client, Resume and unsaved text, planned sets that were never logged; coach, My Training, client app'),('program_import_test','Program spreadsheet import, app side: checks, exercise matching, settling, saving, assign, publish (stub reader and engine)'),('start_week_test','Start a program in any week: assign, change the week later, dates, the same week in both apps'),('catalog_display_test','Standard exercise names, Day 1/2/3 labels, week grid and progress in both apps'),('backup_quota_test','Backup before a merge on a large account under the iPhone storage limit'),('exercise_merge_ui_test','Exercise merge as a variation: history, PRs, tested max, programs, late client workouts, undo, touch input in both apps'),('gestures129_test','Library 1.2.9 gesture arbitration with real touch input: whole workout screen, all tabs, both apps, long press, 3D body, hooks'),('dash129_test','Library 1.2.9 dashboards: Records in History, card reordering, no global search, new client Home, Profile tab'),('lib129_recovery_test','Library 1.2.9 recovery engine and training volume (pure functions, estimates, read-only)'),('lib128_test','Library 1.2.8 data: 17 logged names point at the right definition, nothing else changes'),('lib129_fixes_test','Library 1.2.9 fixes: planned weight 0 kept; [1.6.0] the video cache is gone with the clip player'),('lib128_integration_test','3D demonstration in the exercise page together with the logging sheet, swipes and phone Back'),('heatmap129_test','Library 1.2.9 muscle heatmap: recovery and volume modes, rotation, pinch zoom, selection, gesture isolation, swappable character'),('hm3d129_test','Library 1.2.9 real 3D heat-map character: lazy load, muscles painted on the mesh at every angle, 360 rotation, tap, zoom, GPU freed on leave, 2D fallback'),('phase22_test','Phase 22 invariants (sync code, stored data) and acceptance checks for the built tracks, coach and client app'),('lib128_mus_test','Library 1.2.8 custom-exercise muscles are counted; built-in definitions unchanged'),('lib128_media_test','[1.6.0] no clip, photo sequence, outside film or second demonstration button is left in either app, even with approved clips on offer'),('media_manifest_test','Library 1.2.8 Phase 23A manifest validator (paths, files, hashes, ids, budgets)'),('lib127_test','Library 1.2.7 exact revisions, integer revision acknowledgement, 1.2.5 entry recovery, rest wheels save only on touch'),('lib126_test','Library 1.2.6 revision-checked acknowledgement only, safe failure state, timer and RPE off/on'),('lib125_test','Library 1.2.5 revision order incl. dismissed, unacknowledged items kept, fetch/acknowledge race'),('lib124_test','Library 1.2.4 durable-save-before-acknowledge, revision order for held conflicts'),('lib123_test','Library 1.2.3 same-name re-import safety and sync-conflict review list'),('lib122_test','Library 1.2.2 backup safety, prescription vs performance, history-tagging review'),('lib122_sync_test','Library 1.2.2 trainer-client-trainer round trip and re-import safety'),('lib122_isolation_test','Library 1.2.2 per-client custom exercise and label isolation'),
 ('lib121_roundtrip_test','Library 1.2.1 trainer-client-trainer round trip (mocked Supabase)'),('lib121_test','Library 1.2.1 variation streams, targets, rollback, history tagging'),('lib12_test','Library 1.2 variations, rollback, custom exercises, media'),('lib12_diff_test','Library 1.2 differential vs 1.1, blocked media, wiring'),('lib11_test','Library 1.1 integration, migration, rollback'),('lib11_regress_test','Library 1.1 differential regression vs Phase 21.2'),('lib11_screens','Library 1.1 screens (before/after)'),('phase21_test','Phase 21 core'),('p21_regress_test','Phase 21 regression'),('p21_ux_test','Phase 21 desktop + mobile UX'),('phase21_1_test','Phase 21.1 recommendations / tested max / inactivity'),('scenario_check','Phase 21.2 critical scenarios (screens)'),
 ('phase20_test','Phase 20 blocks'),('phase20_1_test','Phase 20.1 integrity'),('p20_regress_test','Phase 20 regression'),('p20_ux_test','Phase 20 UX')]+[(n+'_test',t) for n,t in [('core','Core'),('workflow','Workflow'),('progdash','Progress dashboard'),('edit','Editing'),('coachnav','Coach navigation'),('navv2','Navigation v2'),('pers','Personal mode'),('pers2','Personal mode 2'),('reliab','Reliability / backup'),('followup','Follow-ups'),('followup2','Follow-ups 2'),('p2pub','Publish to client'),('p5auto','Client auto-sync'),('acct','Account isolation')]]
GROUPS={'phase21_1_test':[('Recommendations (H)',r'^H'),('Tested maximum (M)',r'^M'),('Inactivity and insights (A, G, D)',r'^[AGD]')]}
EXP_FILE=HERE/'expected_counts.json'
args=sys.argv[1:];opt={'out':None,'count':True,'write':False,'timeout':900,'list':False};want=[]
# demo3d160_test plays every approved movement: about 14 minutes alone
LONG={'demo3d160_test':1800}
i=0
while i<len(args):
    a=args[i]
    if a=='--out':opt['out']=args[i+1];i+=1
    elif a=='--timeout':opt['timeout']=int(args[i+1]);i+=1
    elif a=='--no-count-check':opt['count']=False
    elif a=='--write-expected':opt['write']=True
    elif a=='--list':opt['list']=True
    else:want.append(a)
    i+=1
EXP=json.loads(EXP_FILE.read_text(encoding='utf-8')).get('suites',{}) if EXP_FILE.exists() else {}
if opt['list']:
    for n,t in SUITES:print('%-24s %5s  %s'%(n,EXP.get(n,'?'),t))
    print('%-24s %5s  %s'%('build_client_app',EXP.get('build_client_app','?'),'Client app rebuilds identically'),'\n%-24s %5s  %s'%('release_check',EXP.get('release_check','?'),'Release / security scan'));sys.exit(0)
unknown=[w for w in want if w not in [n for n,_ in SUITES]]
if unknown:sys.exit('Unknown suite name(s): '+', '.join(unknown)+'   (python tests/run_all.py --list)')
OUTD=Path(opt['out']).resolve() if opt['out'] else PKG/'results'
if not want and OUTD.exists():shutil.rmtree(OUTD,ignore_errors=True)
(OUTD/'raw').mkdir(parents=True,exist_ok=True)
GLOG=OUTD/'guard.jsonl'
def env_for(name):
    e=dict(os.environ);e.update({'PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8','TL_GUARD_LOG':str(GLOG),'TL_SUITE':name});return e
def run(cmd,name,t):
    t0=time.time()
    try:
        p=subprocess.run([sys.executable]+cmd,capture_output=True,text=True,encoding='utf-8',errors='replace',cwd=str(HERE),timeout=t,env=env_for(name));return p.returncode,p.stdout+p.stderr,time.time()-t0
    except subprocess.TimeoutExpired as e:
        return -9,((e.stdout or b'').decode('utf-8','replace') if isinstance(e.stdout,bytes) else (e.stdout or ''))+'\nTIMEOUT after %ds'%t,time.time()-t0
def guard_counts(name):
    u=x=0
    if GLOG.exists():
        for l in GLOG.read_text(encoding='utf-8',errors='replace').splitlines():
            try:r=json.loads(l)
            except Exception:continue
            if r.get('suite')==name:
                if r['kind']=='unmocked_supabase':u+=1
                else:x+=1
    return u,x
rows=[];bad=0
def add(name,title,rc,o,sec,pl,fl,okx=None):
    global bad
    (OUTD/'raw'/(name+'.txt')).write_text(o,encoding='utf-8')
    gu,gx=guard_counts(name);fails=list(fl)
    ok=(rc==0) if okx is None else okx
    if not fl and rc!=0:fails.append('exit code %s; last output: '%rc+' | '.join([l for l in o.strip().split('\n') if l.strip()][-6:])[:700])
    ex=EXP.get(name);cm=None if ex is None else (len(pl)==ex)
    status='PASS'
    if not ok or fl:status='FAIL'
    elif gu:status='FAIL';fails.append('GUARD: %d request(s) to Supabase were not mocked and were blocked'%gu)
    elif opt['count'] and cm is False:status='COUNT'
    if status!='PASS':bad+=1
    rows.append({'suite':name,'title':title,'status':status,'passed':len(pl),'failed':len(fl),'expected':ex,'count_ok':cm,'seconds':round(sec),'unmocked_supabase_requests':gu,'external_requests_blocked':gx,'failures':fails,'raw':'raw/%s.txt'%name})
    print('  %-26s %-5s %5d passed %3d failed  (expected %s)  %ds'%(name,status,len(pl),len(fl),ex if ex is not None else '-',round(sec)),flush=True)
    for l in fails[:4]:print('     ',l[:240],flush=True)
if not want:
    h=lambda:hashlib.sha256((ROOT/'client'/'app.html').read_bytes()).hexdigest();a=h();rc,o,s=run(['build_client_app.py'],'build_client_app',300);b=h()
    ok=rc==0 and a==b;add('build_client_app','Client app rebuilds identically from the shipped trainer app',rc,o,s,['ok'] if ok else [],[] if ok else ['client app is not identical after rebuilding'],ok)
    rc,o,s=run(['release_check.py',str(ROOT/'index.html'),str(ROOT/'client'/'app.html'),str(ROOT/'client'/'index.html')],'release_check',300);ok=rc==0 and 'clean' in o
    add('release_check','Release / security scan of the 3 app files',rc,o,s,['ok'] if ok else [],[] if ok else ['release scan not clean'],ok)
for n,title in SUITES:
    if want and n not in want:continue
    rc,o,s=run([n+'.py'],n,LONG.get(n,opt['timeout']))
    pl=[l for l in o.split('\n') if l.startswith('PASS')];fl=[l.strip() for l in o.split('\n') if l.startswith('FAIL')]
    add(n,title,rc,o,s,pl,fl,rc==0 and not fl and 'ALL PASS' in o)
    for g,rx in GROUPS.get(n,[]):
        sel=lambda L:[l for l in L if re.match(rx,l.split(': ',1)[1] if ': ' in l else l)]
        rows[-1].setdefault('groups',[]).append({'name':g,'passed':len(sel(pl)),'failed':len(sel(fl))})
tp=sum(r['passed'] for r in rows);tf=sum(r['failed'] for r in rows)
def ver(m):
    try:
        import importlib.metadata as im;return im.version(m)
    except Exception:return '?'
env={'python':sys.version.split()[0],'platform':platform.platform(),'playwright':ver('playwright'),'package':PKG.name,'started':time.strftime('%Y-%m-%d %H:%M:%S'),'app_sha256':hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest()[:16]}
res={'environment':env,'suites':rows,'total_passed':tp,'total_failed':tf,'suites_failed':bad,'all_passed':bad==0,'guard':{'unmocked_supabase_requests':sum(r['unmocked_supabase_requests'] for r in rows),'external_requests_blocked':sum(r['external_requests_blocked'] for r in rows)}}
(OUTD/'results.json').write_text(json.dumps(res,indent=1),encoding='utf-8')
L=['Trainer Log verification results','python %s on %s, playwright %s'%(env['python'],env['platform'],env['playwright']),'']
L.append('%-26s %-6s %7s %7s %9s %6s'%('suite','result','passed','failed','expected','secs'))
for r in rows:L.append('%-26s %-6s %7d %7d %9s %6d  %s'%(r['suite'],r['status'],r['passed'],r['failed'],r['expected'] if r['expected'] is not None else '-',r['seconds'],r['title']))
L+=['','TOTAL: %d checks passed, %d failed across %d runs; %d suite(s) not passing'%(tp,tf,len(rows),bad),'Requests to Supabase that were not mocked: %d (must be 0)'%res['guard']['unmocked_supabase_requests'],'Other external requests blocked by the guard: %d (fonts etc., harmless)'%res['guard']['external_requests_blocked'],'RESULT: '+('ALL PASSED' if bad==0 else 'NOT ALL PASSED')]
(OUTD/'summary.txt').write_text('\n'.join(L)+'\n',encoding='utf-8')
F=[]
for r in rows:
    if r['status']!='PASS':
        F.append('=== %s  [%s]  %s'%(r['suite'],r['status'],r['title']))
        if r['status']=='COUNT':F.append('  expected %s passing checks, got %s'%(r['expected'],r['passed']))
        F+=['  '+x for x in r['failures']];F.append('  full output: '+r['raw']);F.append('')
(OUTD/'failures.txt').write_text('\n'.join(F) if F else 'No failures.\n',encoding='utf-8')
print('\n'+'\n'.join(L[-5:]));print('Results written to '+str(OUTD))
if opt['write'] and bad==0 and not want:
    EXP_FILE.write_text(json.dumps({'note':'passing checks expected per suite (written by run_all.py --write-expected)','total':tp,'suites':{r['suite']:r['passed'] for r in rows}},indent=1),encoding='utf-8');print('expected_counts.json written')
sys.exit(1 if bad else 0)
