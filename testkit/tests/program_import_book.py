"""Builds an invented 16-week strength workbook (.xlsx, standard library only) with the layout of a typical coach's plan:
a guidance sheet with reference lifts and an optional fourth day, and one long sheet of 16 weeks x 3 days. No real client data."""
import io,zipfile
from xml.sax.saxutils import escape
REF={'Squat':(3,310),'Bench press':(4,205),'Deadlift':(5,365)}
def _x(v,d):return round(v*d/5+1e-9)*5 if False else int(v*d/5+.5)*5
def build(cached_off=False):
    g=[['Start here'],['Units','pounds'],['Squat',310],['Bench press',205],['Deadlift',365],['Accessories','Loads are per hand'],['Optional fourth day (easy)'],['Exercise','Sets × reps','Target lb','RPE','Rest','Notes'],['Cable row','2×12','Select','6','60 sec','Easy'],['Calf raise — omit','2×12','Select','6','60 sec','']]
    rows=[['16-week strength program'],[]];H=['Exercise','Sets × reps','% reference','Target lb','RPE','Rest','Actual load','Notes'];n={'rows':0,'pct':0}
    label=lambda w:'Volume' if w<5 else 'Strength' if w<9 else 'Heavier practice' if w<15 else 'Progress check'
    def pct(ex,sr,ref,p,rpe,rest,note='',act=''):
        r=len(rows)+1;val=_x(p,REF[ref][1]);n['pct']+=1;return [ex,sr,p,("ROUND('Start here'!$B$%d*C%d/5,0)*5"%(REF[ref][0],r),val),rpe,rest,act,note]
    def add(x):rows.append(x);n['rows']+=1
    for w in range(1,17):
        rec=w in(4,8,12);rows.append(['Week %d · %s'%(w,'Recovery' if rec else label(w))])
        for day,main,ref,acc in [('Monday · Squat focus','Low-bar squat','Squat',[('Leg extension','3×10–12','Select'),('Pallof press','2×10 / side','Select')]),('Thursday · Bench focus','Paused bench press','Bench press',[('Lat pulldown','3×8–10','Select'),('Ab wheel','2×6–10','BW')]),('Saturday · %s'%('Easy pull' if rec else 'Deadlift focus'),'Conventional deadlift','Deadlift',[('DB lateral raise','3×12–15','15–20')])]:
            rows.append([day+(' · Date: 2/%d'%(2+w) if w==2 else '')]);rows.append(H);p=.65+w*.0123
            if w>8 and not rec:add(pct(main+' — single','Build to 1×1',ref,min(.95,p+.1),'8','3–5 min','Practice'));add(pct(main+' — back-off','3×4',ref,p,'7','3 min'))
            else:add(pct(main,'%d×5'%(2 if rec else 4),ref,.6 if rec else p,'6–7','3–4 min','',185 if w==1 and ref=='Squat' else ''))
            for i,(a,sr,l) in enumerate(acc):
                if rec and i:continue
                add([a,sr,'',l,'7','60 sec','',''])
    if cached_off:
        for x in rows:
            if len(x)>3 and isinstance(x[3],tuple):x[3]=(x[3][0],x[3][1]+20);break
    def col(i):return 'ABCDEFGHIJ'[i]
    def sheet(R):
        o='<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
        for i,r in enumerate(R,1):
            o+='<row r="%d">'%i
            for j,v in enumerate(r):
                a='%s%d'%(col(j),i)
                if v=='':continue
                if isinstance(v,tuple):o+='<c r="%s"><f>%s</f><v>%s</v></c>'%(a,escape(v[0]),v[1])
                elif isinstance(v,(int,float)):o+='<c r="%s"><v>%r</v></c>'%(a,v)
                else:o+='<c r="%s" t="inlineStr"><is><t>%s</t></is></c>'%(a,escape(v))
            o+='</row>'
        return o+'</sheetData></worksheet>'
    R='http://schemas.openxmlformats.org/officeDocument/2006/relationships';P='http://schemas.openxmlformats.org/package/2006/relationships';b=io.BytesIO()
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="%s"><Relationship Id="rId1" Type="%s/officeDocument" Target="xl/workbook.xml"/></Relationships>'%(P,R))
        z.writestr('xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="%s"><sheets><sheet name="Start here" sheetId="1" r:id="rId1"/><sheet name="Program" sheetId="2" r:id="rId2"/></sheets></workbook>'%R)
        z.writestr('xl/_rels/workbook.xml.rels','<Relationships xmlns="%s">%s</Relationships>'%(P,''.join('<Relationship Id="rId%d" Type="%s/worksheet" Target="worksheets/sheet%d.xml"/>'%(i,R,i) for i in(1,2))))
        z.writestr('xl/worksheets/sheet1.xml',sheet(g));z.writestr('xl/worksheets/sheet2.xml',sheet(rows))
    return b.getvalue(),n
