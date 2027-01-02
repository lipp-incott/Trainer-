"""Writes docs/1.6.0-3d-player/BULK_REVIEW.md: every imported exercise after the first 23, and the review queue. python3 tools/demo3d/review_doc.py"""
import json
from pathlib import Path
import embed as E
D=E.ROOT/'docs/1.6.0-3d-player';C=E.C['motions'];Q=json.loads((E.HERE/'review-queue.json').read_text(encoding='utf-8'))['rows'];ok={(a['name'],a['variation']) for a in json.loads((E.HERE/'approvals.json').read_text(encoding='utf-8'))['approved']}
n=lambda m:m['name']+(' / **'+m['variation']+'**' if m['variation'] else '')+(' (also '+', '.join(m['also'])+')' if m.get('also') else '')
o=['# 1.6.0: 200 movements, review list','','Written by tools/demo3d/review_doc.py. The first 23 are in [REVIEW_SHEET.md](REVIEW_SHEET.md). Pictures: bulk-1.jpg to bulk-6.jpg in this folder (furthest pose and a pose between). Judge the movement itself in the review copy.','',
'A match says that equipment, position, grip and direction fit the exercise. It is **not** an approval: nothing below shows in the released app until a row in approvals.json says so.','','## Imported','','| Exercise / variation | Motion | Common mistakes to approve one by one | Start of sha256 | Approval |','|---|---|---|---|---|']
o+=['| %s | `%s` | %s | `%s` | %s |'%(n(m),m['motion'],'; '.join(x[1] for x in m['mistakes']),E.seal(m)[:12],'approved' if (m['name'],m['variation']) in ok else 'open') for m in C[23:]]
for s,t in(('questionable','Questionable: a coach has to decide'),('unmatched','Unmatched: no motion in the pinned snapshot')):
    R=[q for q in Q if q['status']==s];o+=['','## %s (%d)'%(t,len(R)),'','| Exercise / variation | Nearest motion | Why |','|---|---|---|']+['| %s | %s | %s |'%(n(q),'`%s`'%q['nearest'] if q['nearest'] else '',q['reason']) for q in R]
(D/'BULK_REVIEW.md').write_text('\n'.join(o)+'\n',encoding='utf-8');print(len(C)-23,'rows')
