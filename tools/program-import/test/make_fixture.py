"""Generate tiny anonymous OOXML fixture using only the standard library."""
import json, zipfile, pathlib, xml.etree.ElementTree as E
root=pathlib.Path(__file__).parent/'fixtures'
g=json.loads((root/'synthetic-grid.json').read_text())
ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
pack='http://schemas.openxmlformats.org/package/2006/relationships'
with zipfile.ZipFile(root/'synthetic.xlsx','w',zipfile.ZIP_DEFLATED) as z:
 w=E.Element('workbook',{'xmlns':ns,'xmlns:r':rel}); sheets=E.SubElement(w,'sheets')
 rs=E.Element('Relationships',{'xmlns':pack})
 E.SubElement(rs,'Relationship',Id='rIdStyles',Type=rel+'/styles',Target='styles.xml')
 z.writestr('xl/styles.xml',f'<styleSheet xmlns="{ns}"><cellXfs count="1"><xf numFmtId="0"/></cellXfs></styleSheet>')
 types=E.Element('Types',{'xmlns':'http://schemas.openxmlformats.org/package/2006/content-types'})
 E.SubElement(types,'Default',Extension='rels',ContentType='application/vnd.openxmlformats-package.relationships+xml')
 E.SubElement(types,'Default',Extension='xml',ContentType='application/xml')
 E.SubElement(types,'Override',PartName='/xl/workbook.xml',ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml')
 E.SubElement(types,'Override',PartName='/xl/styles.xml',ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml')
 rr=E.Element('Relationships',{'xmlns':pack});E.SubElement(rr,'Relationship',Id='rId1',Type=rel+'/officeDocument',Target='xl/workbook.xml');z.writestr('_rels/.rels',E.tostring(rr))
 for idx,s in enumerate(g['sheets'],1):
  E.SubElement(sheets,'sheet',{'name':s['name'],'sheetId':str(idx),'r:id':f'rId{idx}'})
  E.SubElement(rs,'Relationship',Id=f'rId{idx}',Type=rel+'/worksheet',Target=f'worksheets/sheet{idx}.xml')
  E.SubElement(types,'Override',PartName=f'/xl/worksheets/sheet{idx}.xml',ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
  sh=E.Element('worksheet',{'xmlns':ns}); data=E.SubElement(sh,'sheetData'); rows={}
  for a,c in s['cells'].items():
   n=int(''.join(filter(str.isdigit,a)))
   if n not in rows: rows[n]=E.SubElement(data,'row',r=str(n))
   v=c['v']; tag=E.SubElement(rows[n],'c',r=a,t='n' if isinstance(v,(int,float)) else 'inlineStr')
   if c.get('f'): E.SubElement(tag,'f').text=c['f'].lstrip('=')
   if isinstance(v,(int,float)): E.SubElement(tag,'v').text=str(v)
   else: E.SubElement(E.SubElement(tag,'is'),'t').text=str(v)
  z.writestr(f'xl/worksheets/sheet{idx}.xml',E.tostring(sh))
 z.writestr('xl/workbook.xml',E.tostring(w));z.writestr('xl/_rels/workbook.xml.rels',E.tostring(rs));z.writestr('[Content_Types].xml',E.tostring(types))
