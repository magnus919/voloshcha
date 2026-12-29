"""Marriage-banns observations, distinct from completed marriages."""
import csv,sqlite3,uuid
from pathlib import Path
from ingest_births import person_name,surname_token,precision
BASE=Path(__file__).parent
REF='Voloshcha museum 2-20'
URL='https://kamenyar.info/wp-content/uploads/2025/01/2-20-stysneno.pdf'
SHA='4a0b7a5c900ec98ea749566fd7f3e33a21d9b3f00e6dc0968663b25e6ed04036'
PAGES={5:("b6e60fbc54cdc4a024bf12c1323052949424da0698b7f01358c6928af7d24b57",6),6:("76d0629253e95595012217b841099d28a755774db3c149b84093312a5badc5ce",8),7:("521b8b549a7c8ff32a2fb01444f1869b138ee7a33a80b96ccc775bbf540a5c79",7),3:('375bd804ee5af94965c25186c29851b4a007ee41271d620c14c8a9c8e75a01c6',8),4:('0f531804f4195eaa19fb4cb4b933ebf43f5258c62c6d618c6d5752f0929f22ea',8)}
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-museum-2-20:'+key))

def source(c):
 sid=uid('source')
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Protokol Zapowiedzi Tomus I — Greek Catholic marriage banns, Voloshcha, 1816–1866',URL,SHA,'original','Latn','Historical transcription and source links only; original scans remain at holding institution.'))
 for i,sha,note in [(1,'cbcbec88a07a7299933d1d227999553e5301f07c061cd2ddf2e6dcee2a6b05ef','Cover labelled Protokol Zapowiedzi Tomus I.'),(2,'df63fd86d2ecbcce74031b000d7a4426f7183ba2b68600fd9bb69b3cce867cc1','Inside title page: Protocol of banns of the Greek Catholic parish of Woloszcza, begun 1816.')]:
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid(f'page:{i}'),sid,f'PDF page {i}',URL+f'#page={i}',sha,'non_record',0,note))
 return sid

def ingest(c,path,img):
 sid=source(c);sha,expected=PAGES[img];pg=uid(f'page:{img}')
 rows=list(csv.DictReader(path.open(),delimiter='\t'))
 assert len(rows)==expected and len({r['row'] for r in rows})==expected
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'PDF page {img}',URL+f'#page={img}',sha,'transcribed',expected,'Visible rows on current leaf indexed; background fragments belong to subsequent leaves. Qualified readings retained.'))
 for r in rows:
  rid=uid(f'{img}:{r["row"]}');eid=uid(rid+':banns')
  fields=[k for k in r if k not in ('page','row','groom_name','bride_name','first_normalized','notes','wedding_date','wedding_place')]
  transcript=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in fields)
  conf='qualified' if r['notes'] or '[' in transcript.replace('[blank]','') else 'clear'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'marriage_banns',transcript,'Latn',conf,r['notes'] or None))
  date=r['first_normalized']
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'marriage_banns',r['banns_1'],date,precision(date),'Gregorian (assumed)','Woloszcza parish banns register','Voloshcha parish (individual village not established)',None,rid))
  for k in fields:
   v=r[k];normalized=date if k=='banns_1' else None
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,normalized,'blank' if not v else 'qualified' if '[' in v or (k=='banns_1' and r['year_literal']=='[damaged]') else 'clear',None))
  if r['wedding_date']:
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'reported_wedding_date',r['annotation'],r['wedding_date'],'qualified' if '[' in r['annotation'] or r['year_literal']=='[damaged]' else 'clear','Recorded wedding outcome, not a duplicate wedding event.'))
  if r['wedding_place']:
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'reported_wedding_place',r['annotation'],r['wedding_place'],'qualified' if '[' in r['wedding_place'] else 'clear','Place noted in outcome column; not independently established.'))
  original={}
  def add(role,key,raw,name,notes=None):
   if not raw:return None
   pid=uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
   c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-29T00:00:00Z','provisional'))
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,'Latn',r.get(key+'_age') or None,notes))
   actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
   original[actual]=pid
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'as_written'),actual,oid,raw,'Latn','pl','as_written','observed',None))
   # Direct-name extraction distinguishes own name from parent/spouse references.
   # An uncertain reading is retained as literally transcribed, not normalized blindly.
   if name and '[' not in name:
    if name!=raw:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'other_alias'),actual,oid,name,'Latn','pl','other_alias','observed','Own-name portion of recorded phrase; maiden status not inferred.'))
    normal=person_name(name,surname_token(name))
    if normal:
     for val,script,kind in [(normal[0],'Cyrl','canonical_ukrainian'),(normal[1],'Latn','latin_alias')]:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+kind),actual,oid,val,script,'uk',kind,'proposed','Proposed name normalization, original wording retained.'))
   return actual
  def rel(a,pred,b,note):
   if a and b and a!=b:
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+pred+':'+original[a]+':'+original[b]),a,pred,b,eid,rid,'observed',note))
  for role in ('groom','bride'):
   spouse=add('prospective_'+role,role,r[role],r[role+'_name'],'Named prospective spouse in banns; no marriage inferred.')
   for kind,pred in [('father','father_of'),('mother','mother_of'),('prior_spouse','former_spouse_of')]:
    raw=r[role+'_'+kind]
    if not raw:continue
    # Unclear named references remain attached but relationship is only the role as written.
    ref=add(role+'_'+kind,role+'-'+kind.replace('_','-'),raw,raw,'Named '+kind.replace('_',' ')+' in banns; presence or residence not asserted.')
    rel(ref,pred,spouse,'Explicitly stated relationship in banns.')
  # No spouse_of assertion: banns are not evidence of completed marriage by themselves.
 assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==expected
 return expected
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON')
  for p in PAGES:print(p,ingest(c,BASE/'transcriptions'/f'museum-2-20-banns-p{p:02}.tsv',p))
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert not c.execute('PRAGMA foreign_key_check').fetchall()
