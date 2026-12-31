"""Qualified excerpts from the chronicle on the final leaves of the original 6360 register.
The selected passages are not represented as complete diplomatic transcriptions.
"""
import json
from pathlib import Path
BASE=Path(__file__).parent
PAGES={8969:('1552899','1cb6ac0062184f466fc01f9671879f517a99d39d5c9c7d04a0e8d83997221f6c',7,'286–287'),8970:('1552975','a0f48c32192ef6fbf454235df8c41c9a1d7fd256cf8846f676a2e5d90db6f4b0',2,'288')}
def ingest(c,uid,url,source):
 path=BASE/'transcriptions'/'tsdial-201-4a-6360-final-chronicle.json'
 if not path.exists():return
 rows=json.loads(path.read_text());assert len(rows)==9
 for img,(anchor,sha,n,printed) in PAGES.items():
  assert sum(r['image']==img for r in rows)==n
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid(f'page:{img}'),source,f'Image {img}',url+'#file-'+anchor,sha,'transcribed',n,f'Printed pages {printed}; no births. All separate dated chronicle/certification accounts indexed with qualified selected excerpts.'))
 for r in rows:
  pg=uid(f'page:{r["image"]}');rid=uid(f'{r["image"]}:{r["row"]}');kind=r['event_type'];eid=uid(rid+':'+kind)
  note=r['summary']+' Selected excerpt; omissions marked with ellipses; not a complete diplomatic transcription.'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],kind,r['literal_excerpt'],r['script'],'qualified',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,r['date_literal'],r['date_normalized'],'day','Gregorian' if r['image']==8970 and kind=='parish_register_inspection' or r['date_normalized']=='1877-02-12' else 'Dual Julian/Gregorian','Волоща','Voloshcha',None,rid))
  for k,v,n in [('date_literal',r['date_literal'],r['date_normalized']),('selected_excerpt',r['literal_excerpt'],None),('historical_summary',r['summary'],None)]:c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,n,'qualified',None))
  for i,m in enumerate(r.get('person_mentions',[]),1):
   pid=uid(rid+':person:'+str(i));oid=uid(rid+':observation:'+str(i));role=m['role'];raw=m['name']
   c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31T00:00:00Z','provisional'))
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,r['script'],None,m['note']))
   actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
   for k,n,script,kind in [('literal',raw,r['script'],'as_written'),('latin',m['normalized_name'],'Latn','latin_alias'),('ukrainian','Іосько Діамантштейн','Cyrl','canonical_ukrainian')]:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+k),actual,oid,n,script,'uk' if k=='ukrainian' else None,kind,'observed' if k=='literal' else 'proposed',m['note']))
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
