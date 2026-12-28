"""Compare the certified historical death register against the museum original.
Every copy row has a stable source record UUID, but no new person/event when matched.
"""
import csv, sqlite3, uuid
from pathlib import Path
from ingest_deaths import uid as museum_uid
from ingest_births import precision
BASE=Path(__file__).parent
REF='TsDIAL 201/4a/953 — Voloshcha deaths 1791–1800'
TITLE='Extractus ex libris metricalibus mortuorum ab 1791 ad 1800 inclusive, Woloszcza Greek Catholic parish'
URL='https://archium.tsdial.archives.gov.ua/file-viewer/138212'
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-953-death-copies:'+key))
IMAGES={4345:("1012545","87c856ca4f4ab8ca4c3127522eaaf6aef84f4221cd9943ad8f76eded2cfba067",17),4346:("1012453","179f3b9c2496aef5700c26037eb133040f03169676b85fe0c002dd1539890dd3",36),4347:("1012462","8101e53e0b7aa195233c35dd0a9c84f6f7e8cd5d0c83a2c34dab2c9f4e407d57",36),4348:("1012464","e7588257cf8cc54acc3a4d2634ea1802119df3a253f91d9dc967e5da9c28526e",38),4349:("1012479","ca1a9d509215fd607d9de30c8627738de92e0bed6c6a47e886e55314df2dca50",35),4350:("1012494","fc6e6c85336c17ad16c06b300290744026904edfece77adcc58452f8c5a71c3c",34),4351:("1012553","8bf1268e6e5ef3381f2b83306a3818ea15de3b1600ba305806fcb401b4dd7f9c",16),4356:("1012547","e45ae6b783bd5d78f835bfe73abec3cd51add56d814403aa06aaaa3f6e66319a",17),4357:("1012510","6fc82803f7c4be70872ada237ba7e23c68fe1f10776e0e9020cb13dc3995c529",32),4358:("1012530","1537b9b98839378d284a402993089e7c5291b6f0007080519ab38e5b20d869cc",36),4359:("1012549","78beff0622f90cb4a2b7d23c553c39dd893fcb47814781f6cce66096a91bb371",38),4360:("1012452","0b7c3c7a437ef6e02163f9bdd334fae20a82d53e4eebb4690a4fecb211afe7e2",33),4362:("1012505","c16bff3cd6288b4500ef78075c1efb46807d535fbf8d7639550052fb1b13e838",32),4363:("1012538","1faf29eafcccd7883992dc9fd3961ce890cf8130d7c467d8e4418730fde1ca50",33),4364:("1012504","41767288655964b7f4e0c9f9c1ca65b8f33817fb33508d2792479dce6bb39b28",30)}

# Reviewed readings supplied by the parallel entry when the corresponding museum
# observation has an unreadable name. Keep the existing person and original
# source observation; no extra event participation or inferred kinship.
PARALLEL_NAME_READINGS={
 (4356,'right row 14'):('Ilko Pawlenko [?]','Ілько Павленко [?]','Ilko Pavlenko [?]','Qualified reading of the parallel register, age 90; original given name is unreadable.'),
 (4359,'right row 5'):('Nicolaus Czayko','Микола Чайка','Mykola Chaika','Parallel surname supplies a clearer reading of original S[unclear].')
}

def schema(c):
 old=c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='record_equivalence'").fetchone()
 migrate=old and 'parallel_register_entry' not in old[0]
 if migrate:c.execute('ALTER TABLE record_equivalence RENAME TO record_equivalence_old')
 c.execute("""CREATE TABLE IF NOT EXISTS record_equivalence (
  comparison_record_id TEXT PRIMARY KEY REFERENCES record(id),
  original_record_id TEXT NOT NULL REFERENCES record(id),
  relationship TEXT NOT NULL CHECK(relationship IN('certified_copy_of','parallel_register_entry')),
  review_note TEXT, CHECK(comparison_record_id<>original_record_id))""")
 if migrate:
  c.execute('INSERT INTO record_equivalence SELECT * FROM record_equivalence_old')
  c.execute('DROP TABLE record_equivalence_old')
def ingest(c,path,img):
 fid,sha,expected=IMAGES[img];parallel=img>=4356;sid=uid('source:1801-1810-parallel' if parallel else 'source');pg=uid(f'page:{img}');url=URL+'#file-'+fid
 ref='TsDIAL 201/4a/953 — Voloshcha deaths 1801–1810' if parallel else REF
 title='Woloszcza Greek Catholic parish death register 1801–1810' if parallel else TITLE
 relation='parallel_register_entry' if parallel else 'certified_copy_of'
 label='Parallel register entry' if parallel else 'Certified copy'
 rs=list(csv.DictReader(path.open(),delimiter='\t'))
 assert len(rs)==expected and len({r['row'] for r in rs})==expected
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,URL,None,'original' if parallel else 'certified_copy','Latn','Link only; parallel register entry for the same event; independence unknown.' if parallel else 'Link only; certified copy is not independent evidence of the historical event.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Image {img}',url,sha,'transcribed',expected,'Visually transcribed parallel death register; linked to original museum rows only on evidence-reviewed correspondence.' if parallel else 'Visually transcribed death register copy; linked to original museum rows only on evidence-reviewed correspondence.'))
 for r in rs:
  rid=uid(f'{img}:{r["row"]}')
  keys=['date_literal','house','name_phrase','religion','sex','age','cause','locality_literal']
  tr=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in keys)
  conf='qualified' if r['notes'] or '[' in tr.replace('[blank]','') else 'clear'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'death_parallel' if parallel else 'death_copy',tr,'Latn',conf,r['notes'] or None))
  for k in keys:
   v=r[k];norm=r['date_normalized'] if k=='date_literal' else None
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,norm,'blank' if not v else 'qualified' if '[' in v else 'clear',None))
  if not r['original_page']:
   # No invented event: keep unmatched copy visible on the public source index, pending review.
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'comparison_status','Unmatched copy row, review pending',None,'uncertain','No corresponding original row established.'))
   continue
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
 assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==expected
 return expected
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON');schema(c)
  for img in IMAGES:print(img,ingest(c,BASE/'comparisons'/f'tsdial-201-4a-953-deaths-img{img}.tsv',img))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4361'),uid('source:1801-1810-parallel'),'Image 4361',URL+'#file-1012568','b81b12f727909d0ecec70db2ebdfd6118f6a8c09217996cc752acc9a9ffe1d8b','non_record',0,'Refilmed duplicate of image4360, same rows and page number53; not indexed again.'))
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert not c.execute('PRAGMA foreign_key_check').fetchall()
