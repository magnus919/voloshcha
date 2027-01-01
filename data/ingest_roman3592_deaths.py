"""Original Roman Catholic death register 3592, evidence-sensitive draft.
Apply only after marriage release and verification of each row.
"""
import json,sqlite3,re
from datetime import date
from pathlib import Path
from ingest_births import person_name,surname_token
from ingest_roman3592 import uid,URL
BASE=Path(__file__).resolve().parent

def ingest(c,path):
 d=json.loads(path.read_text())
 sid=uid('source')
 assert c.execute('SELECT 1 FROM source WHERE id=?',(sid,)).fetchone(), 'Run marriage source ingestion first.'
 for img,meta in d['pages'].items():
  rows=[r for r in d['entries'] if str(r['image'])==img]
  assert len(rows)==meta['expected_rows']==len({r['row'] for r in rows})
  pg=uid('page:'+img)
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Image '+img,URL+'#file-'+meta['anchor'],meta['sha256'],meta['status'],meta['expected_rows'],meta['note']))
  for r in rows:
   assert r['kind']=='death' and r['date'][:4]<='1906' and r['burial_date'][:4]<='1906'
   rid=uid(img+':'+r['row']);eid=uid(rid+':death')
   par=d.get('parallel_death_annotations',{}).get(img+':'+r['row'])
   if par:eid=par['event_id']
   raw={k:v for k,v in r.items() if k not in ('image','row','kind','notes') and v is not None}
   cancelled=bool(r.get('cancelled')) or (img=='49' and r['row']=='right row 3')
   if cancelled:raw['entry_status']='cancelled/outside locality, source only'
   c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'death',' | '.join(f'{k}: {v}' for k,v in raw.items()),'Latn','qualified',r['notes']))
   for k,v in raw.items():
    norm=v if k in ('date','burial_date') else {'F':'female','M':'male'}.get(v) if k=='sex' and 'conflict' not in r['notes'] else None
    vflag='qualified' if '[' in str(v) or '?' in str(v) or k in ('sex','house_literal','age_literal') and ('uncertain' in r['notes'] or 'conflict' in r['notes'] or '/' in str(v)) else 'clear'
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),norm,vflag,None))
   if cancelled:continue
   dates=[r['date'],r['burial_date']]
   for val in dates:date.fromisoformat(val if len(val)==10 else val+'-01' if len(val)==7 else val+'-01-01')
   # Original stacked numbers remain qualified source literals. Never infer a renumbering or assign a fake composite building. Two legible numbers get two provisional designation observations, without implying continuity.
   h=r.get('house_literal')
   baseline=h if h and re.fullmatch(r'\d+',h) else h.replace('/',';') if h and re.fullmatch(r'\d+/\d+',h) else None
   scope='Voloshcha parish (individual village not established)'
   c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'death',r.get('date_literal',r['date']),r['date'],{10:'day',7:'month',4:'year'}[len(r['date'])],'Gregorian (assumed)',r.get('locality_literal'),scope,baseline,rid))
   prior_person=None
   if par:
    old=par['annotation_record_id']
    existing=c.execute("SELECT source_record_id,date_normalized FROM event WHERE id=? AND event_type='death'",(eid,)).fetchone()
    assert existing and existing[0] in (old,rid) and (r['date'].startswith(existing[1]) or existing[1]==par.get('earlier_date')),(r,existing)
    legacy=c.execute("SELECT DISTINCT person_id FROM observation WHERE source_record_id=? AND role='deceased'",(old,)).fetchall()
    assert len(legacy)==1,(r,legacy)
    prior_person=legacy[0][0]
    if 'reviewed_literal' in par:
     before=par['earlier_literal'];after=par['reviewed_literal'];br=par['birth_record_id']
     # Explicitly re-reviewed marginal source: preserve old literal as an independent qualified field.
     for rr,field in [(old,'date_literal'),(br,'death_annotation_literal')]:
      present=c.execute("SELECT value_as_written FROM record_field WHERE record_id=? AND field_key=?",(rr,field)).fetchone()
      assert present and present[0] in (before,after),(rr,present)
      c.execute("UPDATE record_field SET value_as_written=?,value_normalized=?,verification='qualified',notes=? WHERE record_id=? AND field_key=?",(after,r['date'],par['note'],rr,field))
      c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)",(rr,'earlier_qualified_death_reading',before,par['earlier_date'],'uncertain',par['note']))
      if rr==old:
       c.execute("UPDATE record SET exact_transcription=replace(exact_transcription,?,?),notes=? WHERE id=?",(before,after,par['note'],rr))
      else:
       c.execute("UPDATE record SET exact_transcription=replace(exact_transcription,?,?) WHERE id=?",(before,after,rr))

    # Reuse prior event/person identity. Original death row supplies house,
    # date and primary citation; earlier marginal annotation remains intact.
    c.execute("UPDATE event SET source_record_id=?,date_original=?,date_normalized=?,date_precision=?,locality_original=?,locality_normalized=?,house_number_original=? WHERE id=?",(rid,r['date_literal'],r['date'],{10:'day',7:'month',4:'year'}[len(r['date'])],r.get('locality_literal'),scope,baseline,eid))
    c.execute("INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)",(old,rid,'parallel_register_entry',par['note']))
    c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)",(rid,'parallel_death_annotation_record',old,old,'clear',par['note']))
   bid=uid(rid+':burial')
   c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(bid,'burial',r.get('burial_literal',r['burial_date']),r['burial_date'],{10:'day',7:'month',4:'year'}[len(r['burial_date'])],'Gregorian (assumed)',r.get('locality_literal'),scope,None,rid))
   people={}
   for key,role in [('deceased','deceased'),('father','father'),('mother','mother'),('spouse','spouse'),('prior_spouse','prior_spouse_reference'),('officiant','burial_officiant_reference')]:
    name=r.get(key)
    if not name:continue
    pid=prior_person if key=='deceased' and prior_person else uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31','provisional'))
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',r.get('age_literal') if key=='deceased' else None,'Named role in original death register. Presence at death not asserted.'))
    actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0];people[key]=actual
    if key!='officiant':c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
    if key in ('deceased','officiant'):c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(bid,oid,role))
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as-written'),actual,oid,name,'Latn',None,'as_written','observed',None))
    clean=name
    sn=surname_token(clean) if '[' not in clean else None
    if key=='deceased' and not sn:
     # Only parent with literal surname; never substitute husband surname for maiden name.
     parent=r.get('father') or (r.get('mother') if 'illeg' in r.get('name_phrase','').casefold() else None)
     if parent and '[' not in parent:sn=surname_token(parent)
    if key=='mother' and name=='Necypor Elisabethae':clean='Elisabethae Necypor';sn='Necypor'
    n=person_name(clean,sn) if '[' not in clean else None
    if n:
     for val,script,kind in [(n[0],'Cyrl','canonical_ukrainian'),(n[1],'Latn','latin_alias')]:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,val,script,'uk' if script=='Cyrl' else None,kind,'proposed','Proposed search normalization; original literal retained.'))
   for key,pred in [('father','father_of'),('mother','mother_of'),('spouse','spouse_of'),('prior_spouse','former_spouse_of')]:
    if key in people and people[key]!=people['deceased']:
     c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':relationship:'+key),people[key],pred,people['deceased'],eid,rid,'observed','Explicit relationship in original death entry.'))
  assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==len(rows)
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON')
  ingest(c,BASE/'transcriptions/tsdial-618-2-3592-roman-deaths.json')
