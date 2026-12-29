"""Ingest the 1811–1820 archival *copy* as primary surviving evidence.
A later matching original must be reconciled as a parallel source, not a new event.
"""
import csv, sqlite3, uuid, re
from pathlib import Path
from ingest_births import person_name, surname_token, precision
BASE=Path(__file__).parent
REF='TsDIAL 201/4a/953 — Voloshcha deaths 1811–1820'
TITLE='Copia libri metrices mortuorum, Woloszcza Greek Catholic parish, 1811–1820'
URL='https://archium.tsdial.archives.gov.ua/file-viewer/138212'
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-953-deaths-1811-1820:'+key))
SOURCE=uid('source')
IMAGES={4390:('1012515','d2b367d75590b8183a5f4e3eb4fffa70e31a4bec7bbbba63996ced3da21dc15e',21),4389:('1012523','1cb27f9014af92b8d220605c75c178e673841b9c5cdbcdbb84b2d7c30ffcd68d',52),4388:('1012550','33bb2580f6c47b31fb5cca86668dc854d26ad6bd3f9deb633b05f183f079d2b1',48),4387:('1012500','41fe22e238d43b94d3496e0c807f57d45c14fdf7760acb1866150ca1ea541ef8',49),4386:('1012507','28cd637a1fcf63ae9691417044e895a5a1176a1c8ae0ebe74972edb47a555c32',50),4385:('1012440','b3ceabf5c568ee8931600d2643ec6e884f686b58505445843c23793c62aff05d',25)}
def ingest(c,path,img):
 fid,sha,expected=IMAGES[img];pg=uid(f'page:{img}');url=URL+'#file-'+fid
 rows=list(csv.DictReader(path.open(),delimiter='\t'))
 assert len(rows)==expected and len({r['row'] for r in rows})==expected
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(SOURCE,REF,TITLE,URL,None,'certified_copy','Latn','Link only. Surviving archival copy used as primary evidence; no matching original yet established.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,SOURCE,f'Image {img}',url,sha,'transcribed',expected,'All visible register entries; title on image 4384; precise individual locality not assumed.'))
 for r in rows:
  rid=uid(f'{img}:{r["row"]}');eid=uid(rid+':death')
  keys=['date_literal','house','name_phrase','religion','sex','age','cause','locality_literal']
  tr=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in keys)
  conf='qualified' if r['notes'] or '[' in tr.replace('[blank]','') else 'clear'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'death',tr,'Latn',conf,r['notes'] or None))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'death',r['date_literal'],r['date_normalized'],precision(r['date_normalized']),'Gregorian (assumed)',r['locality_literal'] or None,'Mainych' if 'Maynicz' in r['locality_literal'] else 'Voloshcha parish (individual village not established)',r['house'] or None,rid))
  for k in keys:
   v=r[k];norm=r['date_normalized'] if k=='date_literal' else {'M':'male','F':'female'}.get(v) if k=='sex' else None
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,norm,'blank' if not v else 'qualified' if '[' in v else 'clear',None))
  def add(role,name,age=None,surname=None,notes=None):
   pid=uid(rid+':person:'+role);oid=uid(rid+':observation:'+role)
   c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-28T00:00:00Z','provisional'))
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',age,notes))
   actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'as_written'),actual,oid,name,'Latn',None,'as_written','observed',None))
   n=person_name(name,surname)
   if n:
    for val,script,kind in [(n[0],'Cyrl','canonical_ukrainian'),(n[1],'Latn','latin_alias')]:
     c.execute('INSERT INTO name_form VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,notes=excluded.notes',(uid(oid+kind),actual,oid,val,script,'uk',kind,'proposed','Proposed normalization; exact register wording retained.'))
   # Explicit "vel" is a documented surname alternative, not a second person.
   alt=re.fullmatch(r"([A-Za-zÀ-ž]+) ([A-Za-zÀ-ž]+) vel ([A-Za-zÀ-ž]+)",name)
   if alt:
    given,base,alternative=alt.groups()
    aliases=[(given+' '+alternative,'Latn',None)]
    normalized=person_name(given,alternative)
    if normalized:aliases.extend([(normalized[0],'Cyrl','uk'),(normalized[1],'Latn','uk')])
    for val,script,language in sorted(set(aliases),key=lambda x:(x[0],x[1],x[2] or "")):
     c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'vel:'+script+':'+val),actual,oid,val,script,language,'other_alias','proposed','Explicit alternate surname after vel; full literal wording preserved.'))
   return actual
  role=r['related_role'];related=r['related_name']
  surname=r['deceased_surname'] or surname_token(r['deceased'])
  if not surname and role=='father' and related:surname=surname_token(related)
  person=add('deceased',r['deceased'],r['age'] or None,surname)
  if related:
   assert role in ('father','mother','spouse','related')
   other=add(role,related,None,surname_token(related),'Named relation; presence at death not asserted.')
   if 'preceding row' in r['notes']:
    note='Named relation resolved from explicit cross-row reference; father is named in preceding entry. Current entry wording preserved in name_phrase.'
    c.execute('UPDATE observation SET notes=? WHERE id=?',(note,uid(rid+':observation:'+role)))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'cross_row_relation_reference',r['name_phrase'],related,'clear',note))
   verb={'father':'father_of','mother':'mother_of','spouse':'spouse_of','related':'related_to'}[role]
   c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':relation'),other,verb,person,eid,rid,'hypothesis' if role=='related' else 'observed',r['notes'] or None))
 assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==expected
 return expected
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON')
  for img in IMAGES:print(img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-953-deaths-img{img}.tsv',img))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4384'),SOURCE,'Image 4384',URL+'#file-1012495','26bb420e38a4c272584f39f5198323c83fcd9e90ac473c9e9937c47b42054509','non_record',0,'Right-hand title identifies this as the copy of Woloszcza death registers 1811–1820. Left-hand blank marriage columns; no death records.'))
  c.execute("UPDATE page SET notes=? WHERE id=?",('All 21 entries on left, signed certification below last 28 December 1820 death. Right-hand title begins 1821–1830 birth register copy, not additional deaths.',uid('page:4390')))
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert not c.execute('PRAGMA foreign_key_check').fetchall()
