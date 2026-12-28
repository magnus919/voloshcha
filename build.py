#!/usr/bin/env python3
"""Build the published historical snapshot; never copy private evidence or DB."""
import csv, json, sqlite3, shutil, sys, uuid
from pathlib import Path
from html import escape
from collections import defaultdict
BASE=Path(__file__).parent
DB=BASE/'data/voloshcha.sqlite'
OUT=BASE/'dist'
def main():
 c=sqlite3.connect(f"file:{DB}?mode=ro",uri=True); c.row_factory=sqlite3.Row
 assert c.execute("PRAGMA integrity_check").fetchone()[0]=='ok'
 assert not c.execute("PRAGMA foreign_key_check").fetchall()
 def rows(q):return [dict(r) for r in c.execute(q)]
 # Only curated historical source material 1900 and earlier. Do not ship the working DB.
 events=rows("SELECT e.*,r.page_id,r.row_locator,r.confidence,r.notes record_notes,p.canonical_url citation,s.archive_ref,s.title source_title FROM event e JOIN record r ON r.id=e.source_record_id JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id WHERE substr(e.date_normalized,1,4) BETWEEN '1500' AND '1900'")
 eid={e['id'] for e in events}; rids={e['source_record_id'] for e in events}
 obs=[o for o in rows("SELECT o.*,ep.event_id FROM observation o JOIN event_participation ep ON ep.observation_id=o.id") if o['event_id'] in eid]
 pids={o['person_id'] for o in obs}
 people=[p for p in rows("SELECT id,status,redirected_to FROM person") if p['id'] in pids]
 names=[n for n in rows("SELECT person_id,name,script,kind,verification FROM name_form") if n['person_id'] in pids]
 records=[r for r in rows("SELECT r.id,r.record_type,r.exact_transcription,r.source_script,r.confidence,r.notes,p.canonical_url citation,p.locator page_locator,r.row_locator,s.archive_ref,s.title source_title FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id") if r['id'] in rids]
 fields=[f for f in rows("SELECT * FROM record_field") if f['record_id'] in rids]
 edges=[r for r in rows("SELECT subject_person_id,predicate,object_person_id,status,record_id,notes FROM relationship_assertion") if r['subject_person_id'] in pids and r['object_person_id'] in pids and r['record_id'] in rids]
 bynames=defaultdict(list)
 for n in names:bynames[n['person_id']].append(n)
 for p in people:
  ns=bynames[p['id']]
  p['names']=ns
  p['display_name']=next((n['name'] for n in ns if n['kind']=='canonical_ukrainian'),next((n['name'] for n in ns if n['kind']=='as_written'),'Unknown'))
  p['latin_name']=next((n['name'] for n in ns if n['kind']=='latin_alias'),next((n['name'] for n in ns if n['kind']=='as_written'),''))
 people.sort(key=lambda p:(p['latin_name'].casefold(),p['id']))
 for p in people:
  p['dates']=sorted({e['date_normalized'] for e in events if any(o['event_id']==e['id'] and o['person_id']==p['id'] for o in obs)})
 assert len({p['id'] for p in people})==len(people)
 for p in people: uuid.UUID(p['id'])
 for r in records: assert r['citation'].startswith('https://')
 if OUT.exists():shutil.rmtree(OUT)
 OUT.mkdir()
 shutil.copytree(BASE/'site',OUT,dirs_exist_ok=True)
 dataset={'version':1,'people':people,'events':events,'observations':obs,'records':records,'relationships':edges,'fields':fields,'coverage':{'pages':len({e['page_id'] for e in events}),'records':len(records),'people':len(people),'events':len(events),'status':'Pilot / work in progress. Selected records; not a complete village transcription.'}}
 (OUT/'data.json').write_text(json.dumps(dataset,ensure_ascii=False,separators=(',',':')))
 # Persistent, shareable static URL per person; no server-side routing required.
 for p in people:
  dest=OUT/'people'/p['id'];dest.mkdir(parents=True)
  template=(BASE/'site/index.html').read_text()
  (dest/'index.html').write_text(template.replace('<title>Voloshcha | Волоща</title>',f'<title>{escape(p["display_name"])} | Волоща</title>'))
 for key,table in [('people',people),('events',events),('observations',obs),('relationships',edges),('records',records),('fields',fields)]:
  flat=[{k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in table]
  if flat:
   with (OUT/f'{key}.csv').open('w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(flat[0]));wr.writeheader();wr.writerows(flat)
 print(json.dumps(dataset['coverage']))
if __name__=='__main__':main()
