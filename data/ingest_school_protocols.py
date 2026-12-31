"""Source-first indexing of the 1879–1897 Voloshcha school council protocol.
Record excerpt and administrative dates are distinct; exhibit serial is not a house number.
"""
import json,sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
URL='https://kamenyar.info/wp-content/uploads/2025/01/2-25-stysneno.pdf'
REF='Voloshcha school museum 2-25 — local school council protocol 1879–1897'
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-school-protocol-2-25:'+key))
def ingest(c):
 path=BASE/'transcriptions'/'museum-2-25-school-protocol.json'
 if not path.exists():return
 d=json.loads(path.read_text());sid=uid('source');c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Protokół czynności local school council, Voloshcha, 1879–1897; selected surviving entries',URL,d.get('artifact_sha256'),'original','Zyyy','Original source linked to museum PDF; no scan published. Qualified selected excerpts, not complete diplomatic transcriptions.'))
 rows=d['entries'];assert len({(r['date'][:4],r['serial']) for r in rows})==len(rows)
 for no,meta in d['pages'].items():
  page=uid('page:'+no);c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(page,sid,'PDF page '+no,URL+'#page='+no,meta['sha256'],meta['status'],meta['expected_rows'],meta['note']))
  c.execute('UPDATE page SET status=?,expected_rows=?,notes=? WHERE id=?',(meta['status'],meta['expected_rows'],meta['note'],page))
 def field(rid,k,v,n=None,verification='qualified',notes=None):
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,n,verification,notes))
 def event(rid,kind,date,date_literal,local='Voloshcha'):
  eid=uid(rid+':'+kind);c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,date_literal,date,('year' if len(date)==4 else 'day') if date else 'unknown','Gregorian (assumed)' if date else None,local,local,None,rid));return eid
 for r in rows:
  year=r['date'][:4];serial=str(r['serial']);rid=uid(f'{year}:{serial}');pg=uid('page:'+str(r['page']));script=r.get('script','Latn');kind='school_administration';note=r['summary']+' Selected qualified excerpt; ellipses mark omissions. The exhibit serial is not a house number.'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,f'{year}, exhibit {serial}',kind,r['literal_excerpt'],script,'qualified',note));eid=event(rid,kind,r['date'],r['date_basis']+' date: '+r['date'])
  for key,val in r.items():
   if key in ('people','page','literal_excerpt','script','summary'):continue
   if isinstance(val,(str,int)):field(rid,key,str(val),val if key.endswith('date') or key=='date' else None)
  people=[]
  for i,m in enumerate(r.get('people',[])):
   pid=uid(rid+f':person:{i}');oid=uid(rid+f':observation:{i}');role=m['role'];raw=m['name'];person_script=m.get('script',script);note='As named in local administrative protocol. Name reading qualified; role is a source claim, not an independently verified outcome.'
   c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31T00:00:00Z','provisional'))
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,person_script,None,note));actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0];people.append(actual)
   for n,sc,kind,lang,ver in [(raw,person_script,'as_written',None,'observed'),(m['normalized'],'Latn','latin_alias',None,'proposed')]+([(m['ukrainian'],'Cyrl','canonical_ukrainian','uk','proposed')] if 'ukrainian' in m else []):
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,n,sc,lang,kind,ver,note))
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
   if 'father_index' in m:
    father=people[m['father_index']];c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+f':father-of:{i}'),father,'father_of',actual,eid,rid,'observed','The protocol explicitly describes the named children as his children; surname is inferred only for the normalized search alias.'))
   if 'mother_index' in m:
    mother=people[m['mother_index']];c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+f':mother-of:{i}'),mother,'mother_of',actual,eid,rid,'observed','The protocol explicitly describes the named child as her child. Name readings qualified; no independent birth event is asserted.'))
   if 'former_spouse_index' in m:
    spouse=people[m['former_spouse_index']];c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+f':former-spouse:{i}'),spouse,'former_spouse_of',actual,eid,rid,'observed','The protocol explicitly describes the petitioner as widow of the named deceased husband. No marriage or death date is asserted.'))
 # The loose certificate is part of the village-held original collection, not an independent record of birth in the other village.
 if cert:=d.get('banns_certificate'):
  pg=uid('page:'+str(cert['page']));rid=uid('loose:1845-banns');kind='banns_attestation'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,cert['locator'],kind,cert['literal_excerpt'],'Latn','qualified',cert['summary']))
  eid=event(rid,kind,cert['certificate_date'],cert['certificate_date_literal'],'Manastyrets (certificate for Voloshcha marriage)')
  for key in ('certificate_date_literal','groom_birth_report','groom_birth_normalized','groom_father_literal','groom_mother_literal','groom_maternal_grandfather_literal','bride_father_literal','bride_mother_literal','bride_maternal_grandfather_literal'):
   field(rid,key,cert[key],cert['groom_birth_normalized'] if key=='groom_birth_report' else None)
  # Exact match reviewed against existing 1845 marriage; observations retain original certificate language.
  marriage=c.execute("SELECT r.id,e.id FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id JOIN event e ON e.source_record_id=r.id WHERE s.archive_ref='Voloshcha museum 2-19' AND p.locator='PDF page 23' AND r.row_locator='left row 1' AND e.event_type='marriage'").fetchall();assert len(marriage)==1
  target,mar_eid=marriage[0]
  roles={}
  for role,lit in [('groom','groom_literal'),('bride','bride_literal'),('groom_father','groom_father_literal'),('groom_mother','groom_mother_literal'),('bride_father','bride_father_literal'),('bride_mother','bride_mother_literal'),('bride_maternal_grandfather_reference','bride_maternal_grandfather_literal')]:
   candidates=c.execute('SELECT DISTINCT person_id FROM observation WHERE source_record_id=? AND role=?',(target,role)).fetchall()
   assert len(candidates)==1,(role,candidates)
   pid=candidates[0][0];oid=uid(rid+':'+role);roles[role]=pid
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,cert[lit],'Latn',None,'Independent banns certificate corroborates the same persons in the marriage entry; no new wedding.'))
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role));c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as_written'),pid,oid,cert[lit],'Latn','pl','as_written','observed',None))
  assert 'groom' in roles and 'bride' in roles
  assert len(roles)==7
  # Named maternal grandfather of the groom, not a guessed link to other Malyk households.
  pid=uid(rid+':groom_maternal_grandfather');oid=uid(rid+':groom_maternal_grandfather_observation');raw=cert['groom_maternal_grandfather_literal'];note='The certificate explicitly identifies Maria as the daughter of Fedor Malik (reading qualified). No connection to other Malik families is asserted.'
  c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31T00:00:00Z','provisional'))
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,'groom_maternal_grandfather_reference',raw,'Latn',None,note));actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
  for n,sc,k,lang,ver in [(raw,'Latn','as_written','pl','observed'),('Fedor Malik','Latn','latin_alias',None,'proposed'),('Федір Малик','Cyrl','canonical_ukrainian','uk','proposed')]:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+k),actual,oid,n,sc,lang,k,ver,note))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'groom_maternal_grandfather_reference'));c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':maternal-grandfather-father-of'),actual,'father_of',roles['groom_mother'],eid,rid,'observed',note))
  banns=c.execute("SELECT r.id FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id WHERE s.archive_ref='Voloshcha museum 2-20' AND p.locator='PDF page 52' AND r.row_locator='left row 1'").fetchall();assert len(banns)==1
  field(banns[0][0],'independent_banns_certificate','Museum 2-25 PDF page 3, loose Świadectwo Zapowiedzi',URL+'#page=3','qualified',cert['summary'])
  field(target,'independent_banns_certificate','Museum 2-25 PDF page 3, loose signed Świadectwo Zapowiedzi',URL+'#page=3','qualified',cert['summary'])
  field(target,'groom_birth_date_reported_on_certificate',cert['groom_birth_report'],cert['groom_birth_normalized'],'qualified','Document reports birth in Mosty; age conflicts with marriage register. No external birth event inferred.')
  rr=uid('loose:1852-preservation-note');c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rr,pg,'loose certificate, later Cyrillic note','parish_commentary',cert['preservation_note_literal'],'Cyrl','qualified',cert['preservation_note_summary']));event(rr,'parish_commentary',cert['preservation_note_date'],cert['preservation_note_date'])
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:c.execute('pragma foreign_keys=ON');ingest(c)
