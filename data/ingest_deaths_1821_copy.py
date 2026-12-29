"""Ingest the 1821–1830 archival *copy* as comparisons and primary surviving evidence.
A later matching original must be reconciled as a parallel source, not a new event.
"""
import csv, sqlite3, uuid, re
from pathlib import Path
from ingest_deaths import uid as museum_uid
from ingest_death_copies import schema
from ingest_births import person_name, surname_token, precision
BASE=Path(__file__).parent
REF='TsDIAL 201/4a/953 — Voloshcha deaths 1821–1830'
TITLE='Copia libri metrices mortuorum, Woloszcza Greek Catholic parish, 1821–1830'
URL='https://archium.tsdial.archives.gov.ua/file-viewer/138212'
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-953-deaths-1821-1830:'+key))
SOURCE=uid('source')
IMAGES={4427: ('1012540', '9c680a60ff376d9b269ffa3a250b4fd3e4cbd17a86a4ca24fcff02be9000bc97', 0), 4428: ('1012533', 'e51701cc55bdb6a8d7f183d7e84f8f03c5593245dbe2b91710a8caf3036b96cf', 5), 4429: ('1012492', '6ae9f0acb944ff97c860e840316b4ac3842b54c6dbc58bc8c3f47a7cda4db837', 16), 4430: ('1012484', '7b43582493d873f0707e163bdbbbf9d5852156aca7944c3052a0bac831ff9ada', 16), 4431: ('1012551', '4693e7db70f8f863ab4206134e703305fde39a5bc46dfdf30db3d1ab8cc6fd4e', 17), 4432: ('1012449', '75c3115d6f17c8f23bbc846da849e38f1cc495986c1132ca242817d14d59ea06', 16), 4433: ('1012497', 'a9116f881a8f0f488c2e6fb0c4eacb12a5659d7abdc98fde7c6e3eecaaf49d65', 16), 4434: ('1012521', '79c03346ec89ead2847bf93ffd2e221beac5771a91aa80e07fd26ded1ab5080c', 17), 4435: ('1012455', '9394bd0838ed5feed2359ec2669e2acda2c8c3201d998a63f4ab3d440fa7849a', 17), 4436: ('1012437', '373e55849964ecce60df29eced18960096135ab37281c1ec6c034aabd7345040', 15), 4437: ('1012559', '7b035df966f93011fa8113f1c0eb97fddcb4c7e4a1caf635cbceae07cd24cdb9', 16)}
IMAGES[4438]=('1012470','b5c639856396a8d16bd574c12dcec65c02cb58f7fa7b404a3756b2fc64629ddb',0)
IMAGES.update({4439: ('1012554', '0aee2fb448c75745ea3ccd0d34822f1c13a0414d23a3c360da8325780ef7fdc9', 16), 4440: ('1012555', '4a4940999f0cded61bcae329232b90b885635c188d4ff1a2558c18718788ece2', 16), 4441: ('1012473', 'f733589a7e48578af916b0f3b9b43639e30302dda52927bb2d697ae095dc9ab1', 15), 4442: ('1012459', 'b179485b14e5a3c314807edd7da11cb7fd1fb51cb5bd3933d61a3b2e81c33cc6', 15)})
IMAGES.update({4443: ('1012543', '8b6c273a51a7a522e5aa349f49be4c3fcdb5a52337cecca36edb40859c03c8f5', 15), 4444: ('1012579', 'a111893db6b89df81d636b9862a33921ca7f91e48b2a68ffea64a3ae1cffacea', 0), 4445: ('1012439', '32eb3cc00462b5e34fa1c863c2461fe9fbe248988ebb95db47b0495f6eee9706', 18), 4446: ('1012506', '217c63f1110bd2111fece425edf60c95db36b866b6444f93bb846217711fd74e', 16), 4447: ('1012534', '4ac68e2aaacb27693ea79929158bbb8b696ce79cc4b3982a0516dd1a5f4d810a', 15), 4448: ('1012454', '4a9d210b1616ced4e360393f60e7a44906438359938d068ca2e80dff9561847b', 16), 4449: ('1012457', 'a4b6068527b1268b465f1f4c43217aa690ce3af9285a5216f5ef396d7acec6b1', 1), 4450: ('1012580', 'fea1dae2a552ea95cc999b252fb284a9eafaa50275e61de41f7ecf56413b7520', 0)})
PARALLEL_NAME_READINGS={
 (4434,'right row 9'):('Joannes Lew v. Babyn','Іван Лев','Ivan Lev','Certified copy reads Joannes Lew vel Babyn; earlier original reading was qualified. Both preserved.'),
 (4436,'left row 7'):('Maria Stecyszyn','Марія Стецишин','Mariia Stetsyshyn','Certified copy clarifies the given name Maria, previously qualified as Mafia; married surname in entry.')
}
def ingest_primary(c,path,img):
 fid,sha,expected=IMAGES[img];pg=uid(f'page:{img}');url=URL+'#file-'+fid
 rows=list(csv.DictReader(path.open(),delimiter='\t'))
 assert len({r['row'] for r in rows})==len(rows)
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(SOURCE,REF,TITLE,URL,None,'certified_copy','Latn','Link only. Surviving archival copy used as primary evidence; no matching original yet established.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,SOURCE,f'Image {img}',url,sha,'transcribed',expected,'All visible register entries; title on image 4427; precise individual locality not assumed.'))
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
 return len(rows)
def ingest_comparison(c,path,img):
 fid,sha,expected=IMAGES[img];parallel=True;sid=SOURCE;pg=uid(f'page:{img}');url=URL+'#file-'+fid
 ref=REF;title=TITLE;relation='certified_copy_of';label='Certified copy of matching death entry'
 rs=list(csv.DictReader(path.open(),delimiter='\t'))
 assert len({r['row'] for r in rs})==len(rs)
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,URL,None,'certified_copy','Latn','Link only; certified copy is not independent evidence of the historical event.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Image {img}',url,sha,'transcribed',expected,'Visually transcribed parallel death register; linked to original museum rows only on evidence-reviewed correspondence.' if parallel else 'Visually transcribed death register copy; linked to original museum rows only on evidence-reviewed correspondence.'))
 for r in rs:
  rid=uid(f'{img}:{r["row"]}')
  keys=['date_literal','house','name_phrase','religion','sex','age','cause','locality_literal']
  tr=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in keys)
  conf='qualified' if r['notes'] or '[' in tr.replace('[blank]','') else 'clear'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'death_copy',tr,'Latn',conf,r['notes'] or None))
  for k in keys:
   v=r[k];norm=r['date_normalized'] if k=='date_literal' else None
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,norm,'blank' if not v else 'qualified' if '[' in v else 'clear',None))
  if not r['original_page']:
   raise ValueError(('Comparison requires matched original',r))
  original=c.execute('SELECT id FROM record WHERE page_id=? AND row_locator=?',(museum_uid('page:'+r['original_page']),r['original_row'])).fetchall()
  assert len(original)==1,(r,original)
  oid=original[0][0]
  original_event=c.execute("SELECT date_normalized,house_number_original FROM event WHERE source_record_id=? AND event_type='death'",(oid,)).fetchone()
  assert original_event,(r,original)
  assert precision(r['date_normalized'])
  if original_event[0]!=r['date_normalized'] or (original_event[1] or '')!=r['house']:
   assert r['notes'],("Date/house variation requires explicit review note",r,original_event)
  c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,oid,relation,r['notes'] or (label+' matches the same event; independence not established.' if parallel else 'Matching entry in certified copy; not independent evidence.')))
  if (img,r['row']) in PARALLEL_NAME_READINGS:
   raw,cy,latin,note=PARALLEL_NAME_READINGS[(img,r['row'])]
   people=c.execute("SELECT person_id FROM observation WHERE source_record_id=? AND role='deceased'",(oid,)).fetchall()
   assert len(people)==1
   pid=people[0][0];obsid=uid(rid+':deceased-name-reading')
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(obsid,rid,pid,'deceased',raw,'Latn',r['age'] or None,note))
   for n,script,kind,verification,language in [(raw,'Latn','as_written','observed',None),(cy,'Cyrl','canonical_ukrainian','proposed','uk'),(latin,'Latn','latin_alias','proposed','uk')]:
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(obsid+kind),pid,obsid,n,script,language,kind,verification,note))
  # Existing timeline tools also expose copy citation via canonical record fields.
  k='comparison_copy_'+str(img)+'_'+r['row'].replace(' ','_')
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(oid,k,f'{ref}; Image {img}; {r["row"]}',url,'qualified' if r['notes'] else 'clear',label+'; '+tr+(' | '+r['notes'] if r['notes'] else '')))
 return len(rs)

if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON');schema(c)
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(SOURCE,REF,TITLE,URL,None,'certified_copy','Latn','Link only; certified copy is not independent evidence of the historical event. After surviving original ends, it is primary surviving evidence.'))
  for img,(fid,sha,expected) in sorted(IMAGES.items()):
   pg=uid(f'page:{img}');url=URL+'#file-'+fid
   note='Refilmed duplicate of image4437, folios18–19, same 16 entries. No duplicate records.' if img==4438 else 'Refilmed duplicate of image4443, folios28–29, same 15 entries.' if img==4444 else 'Intentionally refilmed duplicate of image4449 (left death folio38; right earlier births).' if img==4450 else 'Final death entry on left folio38; certification by priest Michael Janowski and school assistant Onophrius Czayka. Right side resumes earlier birth series.' if img==4449 else 'Title identifies 1 January 1821–31 December 1830 death-register copy.' if not expected else 'All visible death entries. Entries before end of surviving museum original are comparisons; later entries are primary surviving evidence.'
   c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,SOURCE,f'Image {img}',url,sha,'transcribed' if expected else 'non_record',expected,note))
   count=0
   for kind,fn in [('comparisons',ingest_comparison),('transcriptions',ingest_primary)]:
    f=BASE/kind/f'tsdial-201-4a-953-deaths-img{img}.tsv'
    if f.exists():count+=fn(c,f,img)
   assert count==expected,(img,count,expected)
   assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==expected
   print(img,count)
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert not c.execute('PRAGMA foreign_key_check').fetchall()
