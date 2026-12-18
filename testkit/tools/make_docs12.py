import json,csv,re
from pathlib import Path
R=Path(__file__).resolve().parent.parent;D=R/'docs';D.mkdir(exist_ok=True)
C=json.load(open(R/'data/exercise-catalog-1.2.json'));G=json.load(open(R/'data/review/gap-candidates.json'));LOG=json.load(open(R/'data/reconciliation-log.json'))
REV=json.load(open(R/'data/review/catalog-review.json'))
rows=REV if isinstance(REV,list) else REV.get('rows',REV.get('items',[]))
adds={a['name'].lower():a for a in C['additions']}
# ---- merge + alias table
with open(D/'MERGE_AND_ALIAS_TABLE.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['kind','from','to','variation','status','class','note'])
    for m in C['merges']:w.writerow(['merge',m['from'],m['to'],m.get('v',''),m['status'],m.get('class',''),m.get('note','')])
    for a in C['aliases']:
        for n in a['names']:w.writerow(['alias',n,a['to'],'','applied','alias of an existing entry',a.get('note','')])
    for n in C['archive']:w.writerow(['archive',n,'','','ready','archived, history kept',''])
md=['# Merge and alias table (Library 1.2)','','Permanent ids are kept; nothing here changes a stored id. A merge row renames records on apply (with a rollback stamp); `variation` is stamped only for the names the owner decided.','','| From | To | Variation | Status | Note |','|---|---|---|---|---|']
for m in C['merges']:md.append('| %s | %s | %s | %s | %s |'%(m['from'],m['to'],m.get('v','') or '—',m['status'],(m.get('note','') or '').replace('|','/')))
md+=['','## Aliases (names that resolve to an existing library entry)','','| Alias | Resolves to |','|---|---|']
for a in C['aliases']:
    for n in a['names']:md.append('| %s | %s |'%(n,a['to']))
md+=['','Archived (history kept): '+', '.join(C['archive'])]
(D/'MERGE_AND_ALIAS_TABLE.md').write_text('\n'.join(md)+'\n')
# ---- reconciliation findings incl. gap classification
gl=[]
for g in G:
    n=g['name'];a=adds.get(n.lower());l=[x for x in LOG if x['item'].lower()==n.lower()]
    if a:cl='Added as an original-text definition (no media)'
    elif l:cl=l[0]['decision']
    else:cl='Not added. No owner decision yet; stays a candidate (review note: '+g.get('reason','').rstrip('.')+')'
    gl.append((n,cl))
out=['# Reconciliation findings and gap classification','','## Gap candidates (32 from the review)','','| Candidate | Outcome |','|---|---|']+['| %s | %s |'%x for x in gl]
out+=['','## Reconciliation log (every decision, with reason)','','| Item | Source | Decision | Reason |','|---|---|---|---|']+['| %s | %s | %s | %s |'%(x['item'],x['source'],x['decision'],x['reason'].replace('|','/')) for x in LOG]
DUP=json.load(open(R/'data/review/duplicate-review.json'))
ap={a['to'].lower() for a in C['aliases']}|{n.lower() for a in C['aliases'] for n in a['names']}
out+=['','## Duplicate review groups (26 from the review)','','| Recommendation | Exercises | Outcome in 1.2 |','|---|---|---|']
napp=0
for g in DUP:
    hit=any(e.lower() in ap for e in g['exercises'])
    if g['recommendation']=='Alias recommended' and not hit:napp+=1
    out.append('| %s | %s | %s |'%(g['recommendation'],' / '.join(g['exercises']),('Applied as an alias' if hit else 'Recommended only, NOT applied (needs your decision)') if g['recommendation']=='Alias recommended' else ('Kept separate / conditional: no group-wide change'+(' (one name here is an alias by owner decision: see the alias table)' if hit else ''))))
out.append('');out.append('Alias-recommended groups not applied: %d'%napp)
(D/'RECONCILIATION.md').write_text('\n'.join(out)+'\n')
# ---- movement families and variation definitions
fam={}
for r in rows:
    f=r.get('movement_family')
    if f:fam.setdefault(f,[]).append(r.get('name') or r.get('exercise'))
fm=['# Movement families and variation definitions','','## Variation sets (the labels the app offers)','','A variation is an optional label on a logged or prescribed exercise. Missing means "unspecified". Trainers can add their own labels per exercise.','','| Applies to (keys) | Labels |','|---|---|']
for v in C['variations']:fm.append('| %s | %s |'%(', '.join(v['keys']),', '.join('%s (`%s`)'%(l,i) for i,l in v['opts'])))
fm+=['','## Movement families (from the ChatGPT review, advisory only)','','The app does not use families for any calculation. They are a reference for deciding which entries may be offered as variations of one another.','','| Family | Entries (%d families)|'%len(fam),'|---|---|']
for f in sorted(fam):fm.append('| %s | %d: %s |'%(f,len(fam[f]),', '.join(str(x) for x in fam[f][:6])+(' …' if len(fam[f])>6 else '')))
(D/'MOVEMENT_FAMILIES_AND_VARIATIONS.md').write_text('\n'.join(fm)+'\n')
# ---- incorrect media
mh=['# Incorrect media report','','Hidden (confirmed by the owner). The shared picture is NOT deleted: it stays with the entry it belongs to. The exercise name resolves to a new definition with no picture and shows the existing clean "no picture" state, instructions and logging.','','| Exercise | Was showing | Why |','|---|---|---|']
for m in C['media_hide']:mh.append('| %s | %s | %s |'%(m['name'].title(),m['wrong'].title(),m['why']))
mh+=['','## Other additions that no longer borrow a neighbour\'s picture','','These names used to resolve, through an old name map, to a different (related) entry and showed that entry\'s pictures. They are now their own definitions with no picture. This is conservative; a picture can be re-attached once a correct one exists. The old pictures are untouched.','','Shrug (was Dumbbell Shrug), Dumbbell Romanian Deadlift (was Romanian Deadlift), Pendlay Row (was Bent Over Barbell Row), Dumbbell Snatch (was Snatch), Wagon Romanian Deadlift (was Romanian Deadlift).','','## Not changed, needs owner confirmation','','- The review flagged further pictures whose how-to text or demonstration looks wrong. Only the seven above were confirmed, so nothing else was hidden.','- Written instructions on existing library entries were not edited (they belong to the existing dataset). Incorrect ones should be listed by the owner or replaced by ChatGPT\'s coaching drafts.','- BOSU Ball Squat and BOSU Ball Push-Up are new definitions with no picture, so no wrong demonstration is possible.']
(D/'INCORRECT_MEDIA_REPORT.md').write_text('\n'.join(mh)+'\n')
print('docs ok',len(C['merges']),len(fam))
