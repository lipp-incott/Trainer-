"""Library 1.2.9 stand-in media: map the exercises-library dataset (github.com/plataformafitness/exercises-library,
data MIT, media (c) Gym visual) to Trainer Log's permanent exercise ids. Data only: no media is read or copied.

  python tools/gymvisual_map.py PATH/TO/exercises-library-clone

Writes media/gymvisual-map.json (proposed matches, ids only) and docs/gymvisual-mapping.csv (every one of our 924
definitions with its best candidate, score and verdict, for the owner's review).
Verdicts:
  exact    same name after normalising spelling (plural, hyphens, "push-up"/"pushup", word order kept) and compatible
           equipment -> proposed
  tokens   same words in a different order, compatible equipment -> proposed
  review   a plausible candidate exists but name or equipment differs -> owner decides, NOT proposed
  none     nothing close -> keeps today's picture
A dataset exercise is proposed for at most one of our definitions; if two of ours claim it, both go to review."""
import json,re,sys,csv,difflib
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
SYN=[(r'\bpush ?ups?\b','push up'),(r'\bpull ?ups?\b','pull up'),(r'\bchin ?ups?\b','chin up'),(r'\bsit ?ups?\b','sit up'),(r'\bstep ?ups?\b','step up'),
     (r'\bbicep\b','biceps'),(r'\btricep\b','triceps'),(r'\bdumbbells\b','dumbbell'),(r'\bkettlebells\b','kettlebell'),(r'\bbarbells\b','barbell'),
     (r'\be ?z\b','ez'),(r'\bez curl bar\b','ez barbell'),(r'\bez bar\b','ez barbell'),(r'\bflyes\b','fly'),(r'\bflys\b','fly'),(r'\bflies\b','fly'),
     (r'\bcrunches\b','crunch'),(r'\braises\b','raise'),(r'\bcurls\b','curl'),(r'\brows\b','row'),(r'\bextensions\b','extension'),(r'\blunges\b','lunge'),
     (r'\bsquats\b','squat'),(r'\bpresses\b','press'),(r'\bshrugs\b','shrug'),(r'\bdips\b','dip'),(r'\bthrusts\b','thrust'),(r'\bpulldowns?\b','pulldown'),
     (r'\blat pull down\b','lat pulldown'),(r'\blateral pulldown\b','lat pulldown'),(r'\bside lateral raise\b','lateral raise'),(r'\bpushups?\b','push up'),(r'\bpullups?\b','pull up'),(r'\bstanding\b','standing'),(r'\bmedium grip\b',''),(r'\bwith\b',''),(r'\bthe\b',''),(r'\ba\b',''),(r'\bon\b','')]
def norm(s):
    s=s.lower().replace('&',' and ');s=re.sub(r'\(.*?\)',' ',s);s=re.sub(r'[^a-z0-9]+',' ',s)
    for a,b in SYN:s=re.sub(a,b,s)
    return ' '.join(w for w in s.split() if w)
# equipment families: ours (free-exercise-db words) vs dataset words
EQ={'barbell':{'barbell','olympic barbell','trap bar','smith machine'},'dumbbell':{'dumbbell'},'body only':{'body weight','assisted','weighted'},
    'cable':{'cable','rope'},'machine':{'leverage machine','smith machine','sled machine','assisted','stationary bike','elliptical machine','stepmill machine','skierg machine','upper body ergometer'},
    'kettlebells':{'kettlebell'},'bands':{'band','resistance band'},'medicine ball':{'medicine ball'},'exercise ball':{'stability ball','bosu ball'},
    'foam roll':{'roller','wheel roller'},'e-z curl bar':{'ez barbell'},'other':None,'':None}
def eq_ok(ours,theirs):
    s=EQ.get(ours or '',None);return True if s is None else theirs in s
# leading words the dataset uses for its equipment; removed only when they agree with the record's own equipment
PRE={'barbell':['barbell'],'olympic barbell':['olympic barbell','barbell'],'dumbbell':['dumbbell'],'cable':['cable'],'leverage machine':['lever'],
     'smith machine':['smith'],'band':['band'],'resistance band':['resistance band','band'],'kettlebell':['kettlebell'],'ez barbell':['ez barbell'],
     'sled machine':['sled'],'trap bar':['trap bar'],'stability ball':['stability ball'],'medicine ball':['medicine ball'],'rope':['rope'],'roller':['roller']}
OURPRE={'barbell':['barbell'],'dumbbell':['dumbbell'],'cable':['cable'],'kettlebells':['kettlebell'],'bands':['band'],'e-z curl bar':['ez barbell'],'machine':['machine','lever']}
PRIMARY={'barbell':{'barbell','olympic barbell'},'machine':{'leverage machine','sled machine'},'body only':{'body weight'},'dumbbell':{'dumbbell'},'cable':{'cable'}}
def strip(n,pre):
    for p in pre:
        if n.startswith(p+' '):return n[len(p)+1:]
    return n
def core(name,pre):return strip(norm(re.sub(r'\(.*?\)',' ',name)),pre)
def main():
    if len(sys.argv)<2:raise SystemExit(__doc__)
    src=Path(sys.argv[1]);gv=json.load(open(src/'data'/'exercises.json',encoding='utf-8'))
    cat=json.load(open(ROOT/'phase23'/'catalog-snapshot.json',encoding='utf-8'))
    G=[{'id':g['id'],'name':g['name'],'eq':g['equipment'],'core':core(g['name'],PRE.get(g['equipment'],[])),'full':norm(re.sub(r'\(.*?\)',' ',g['name'])),'par':'(' in g['name']} for g in gv]
    rows=[]
    for c in cat:
        eq=c.get('equipment','');n=core(c['name'],OURPRE.get(eq,[]));ts=sorted(n.split())
        C=[g for g in G if eq_ok(eq,g['eq'])]
        if eq in PRIMARY and any(g['eq'] in PRIMARY[eq] for g in C if g['core']==n or g['full']==n):C=[g for g in C if g['eq'] in PRIMARY[eq]]
        ex=[g for g in C if g['core']==n or g['full']==n];tk=[g for g in C if sorted(g['core'].split())==ts]
        v=None;best=None;sc=0
        for lst,lab in((ex,'exact'),(tk,'tokens')):
            if lst and not v:
                plain=[g for g in lst if not g['par']]
                if len(plain)==1:best,v,sc=plain[0],lab,1.0
                else:best,v,sc=(plain or lst)[0],'review',1.0
        if not v:
            sc_=[(difflib.SequenceMatcher(None,n,g['core']).ratio(),g) for g in C]
            sc_.sort(key=lambda x:(-x[0],x[1]['par']))
            if sc_ and sc_[0][0]>=0.75:sc,best,v=round(sc_[0][0],2),sc_[0][1],'review'
            else:v='none'
        if v in('exact','tokens') and eq in PRIMARY and best['eq'] not in PRIMARY[eq]:v='review'   # e.g. our barbell press vs their smith machine
        rows.append({'our_id':c['id'],'our_name':c['name'],'our_equipment':eq,'gv_id':best['id'] if best else '','gv_name':best['name'] if best else '','gv_equipment':best['eq'] if best else '','score':sc,'verdict':v})
    claim={}
    for r in rows:
        if r['verdict'] in('exact','tokens'):claim.setdefault(r['gv_id'],[]).append(r)
    for k,rs in claim.items():
        if len(rs)>1:
            for r in rs:r['verdict']='review';r['note']='dataset exercise also matches '+', '.join(x['our_name'] for x in rs if x is not r)
    prop={r['our_id']:{'gv_id':r['gv_id'],'gv_name':r['gv_name'],'match':r['verdict']} for r in rows if r['verdict'] in('exact','tokens')}
    out={'version':1,'source':'github.com/plataformafitness/exercises-library (data MIT; media (c) Gym visual https://gymvisual.com/, licence required)',
         'note':'Proposed id matches only. No media. Generated by tools/gymvisual_map.py; owner reviews docs/gymvisual-mapping.csv.','map':dict(sorted(prop.items()))}
    (ROOT/'media'/'gymvisual-map.json').write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n',encoding='utf-8')
    with open(ROOT/'docs'/'gymvisual-mapping.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['verdict','our_id','our_name','our_equipment','gv_id','gv_name','gv_equipment','score','note']);w.writeheader()
        for r in sorted(rows,key=lambda r:(['exact','tokens','review','none'].index(r['verdict']),r['our_name'])):w.writerow(r)
    from collections import Counter
    c=Counter(r['verdict'] for r in rows);print(dict(c),'proposed',len(prop),'of',len(rows))
if __name__=='__main__':main()
