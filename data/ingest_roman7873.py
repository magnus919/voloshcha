"""Source-specific Roman Catholic Voloshcha register; source reference and literal role names retained."""
import json, sqlite3, uuid, re
from pathlib import Path
from ingest_births import person_name, surname_token
BASE=Path(__file__).resolve().parent
REF='TsDIAL 201/4a/7873 — Voloshcha Roman Catholic births'
URL='https://archium.tsdial.archives.gov.ua/file-viewer/145146'
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-roman-7873:'+key))
def ingest(c):
 d=json.loads((BASE/'transcriptions/tsdial-201-4a-7873-roman.json').read_text())
 sid=uid('source');c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Original Roman Catholic community birth and baptism register, Voloshcha, archival catalog 1872–1933; public historical selection through 1906',URL,None,'original','Latn','Mixed archival file, Medenychi sections excluded. No scans hosted; later notes/events outside 1906 publication ceiling excluded.'))
 def field(rid,k,v,n=None,notes=None):
  if v not in (None,''):c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),n,'qualified' if '[' in str(v) or 'qualified' in str(v) else 'clear',notes))
 for img,meta in d['pages'].items():
  rows=[r for r in d['entries'] if str(r['image'])==img]; chronicles=[r for r in d.get('chronicles',[]) if str(r['image'])==img]; assert len(rows)+len(chronicles)==meta['expected_rows'],(img,len(rows),len(chronicles))
  pg=uid('page:'+img);link=URL+'#file-'+meta['anchor']
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Image '+img,link,meta['sha256'],meta['status'],meta['expected_rows'],meta['note']))
  c.execute('UPDATE page SET status=?,expected_rows=?,notes=? WHERE id=?',(meta['status'],meta['expected_rows'],meta['note'],pg))
  for r in rows:
   assert r['birth_date'] and r['birth_date'][:4]<='1906' and (not r.get('baptism_date') or r['baptism_date'][:4]<='1906')
   rid=uid(img+':'+r['row']);note=r.get('notes','');stillborn=r.get('birth_outcome')=='stillborn'
   if stillborn:assert not r['baptism_date'] and not r['child'] and not any(r.get(k) for k in ('godfather','godmother','priest'))
   roles={'child':'child','father':'father','mother':'mother','paternal_grandfather':'paternal_grandfather_reference','paternal_grandmother':'paternal_grandmother_reference','maternal_grandfather':'maternal_grandfather_reference','maternal_grandmother':'maternal_grandmother_reference','godfather':'godfather','godmother':'godmother','midwife':'midwife','priest':'baptizing_priest','supplemental_ceremony_officiant':'supplemental_ceremony_officiant'}
   raw={k:v for k,v in r.items() if k not in ('image','row','notes','birth_date','baptism_date') and not k.endswith('_proposed_surname') and k not in ('legitimation_date','supplemental_ceremony_date','baptism_by_midwife','parallel_original_record_id','parallel_note')}
   literal=' | '.join(k+': '+str(v) for k,v in raw.items() if v)
   c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'birth_parallel' if r.get('parallel_original_record_id') else 'stillbirth' if stillborn else 'birth_and_baptism' if r.get('baptism_date') else 'birth',literal,'Latn','qualified',note))
   for k,v in raw.items():field(rid,k,v,r['birth_date'] if k=='birth_literal' else r.get('baptism_date') if k=='baptism_literal' else None)
   # This one published row was re-read from the rotated original against
   # the exact marriage register it cites. Update the record in place,
   # preserving UUIDs and the superseded reading in the source note.
   corrected_caecilia=(img=='125' and r['row']=='loose page 121 row 2')
   if corrected_caecilia:
    assert rid=='742aa3b4-e4ff-5a90-951f-f8ce588e1e39'
    c.execute('UPDATE record SET exact_transcription=?,notes=? WHERE id=?',(literal,note,rid))
    for k in ('mother','maternal_grandfather','maternal_grandmother'):
     v=r[k]
     c.execute('UPDATE record_field SET value_as_written=?,verification=? WHERE record_id=? AND field_key=?',(v,'qualified' if '[' in v else 'clear',rid,k))

   if stillborn:c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'child','',None,'clear','No child name recorded; explicitly stillborn.'))
   field(rid,'denomination','Roman Catholic community register',None,'Source catalog denomination; individual religion marks retained separately.')
   for k,v in r.items():
    if k.endswith('_proposed_surname'):field(rid,k,v,None,'Proposed search alias from explicit parentage, not part of name as written.')
   if r.get('parallel_original_record_id'):
    target=r['parallel_original_record_id'];assert c.execute("SELECT 1 FROM record WHERE id=?",(target,)).fetchone();assert c.execute("SELECT date_normalized FROM event WHERE source_record_id=? AND event_type='birth'",(target,)).fetchone()[0]==r['birth_date']
    c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,target,'parallel_register_entry',r['parallel_note']))
    field(rid,'comparison_note',r['parallel_note'])
    date=r.get('baptism_date');old=c.execute("SELECT id,date_normalized FROM event WHERE source_record_id=? AND event_type='baptism'",(target,)).fetchone();assert old
    if date and old[1] is None:
     c.execute("UPDATE event SET date_normalized=?,date_original=?,date_precision='day',calendar='Gregorian (assumed)' WHERE id=?",(date,r['baptism_literal'],old[0]))
     field(target,'baptism_date_parallel',r['baptism_literal'],date,'Date from Roman Catholic parallel register; original Greek entry did not specify baptism date. '+link)
    elif date:assert date==old[1],(rid,target,date,old[1])
    if r.get('legitimation_date'):assert c.execute("SELECT date_normalized FROM event WHERE source_record_id=? AND event_type='legitimation'",(target,)).fetchone()[0]==r['legitimation_date']
    continue
   events={}
   for kind in ('birth','baptism'):
    date=r.get(kind+'_date')
    if not date:continue
    eid=uid(rid+':'+kind);events[kind]=eid
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,r.get(kind+'_literal',date),date,'day' if len(date)==10 else 'month' if len(date)==7 else 'year','Gregorian (assumed)',r.get('locality_literal','Voloshcha (register context)'),'Voloshcha',(r.get('house') or None) if kind=='birth' else None,rid))
   if r.get('legitimation_date'):
    date=r['legitimation_date'];assert date[:4]<='1906';eid=uid(rid+':legitimation');events['legitimation']=eid
    field(rid,'legitimation_date_literal',r['legitimation_date_literal'],date,'Subsequent marriage explicitly dated in annotation; not a marriage-register transcription.')
    c.execute("UPDATE record_field SET value_normalized=?,notes=? WHERE record_id=? AND field_key='legitimation_date_literal'",(date,'Subsequent marriage explicitly dated in annotation; not a marriage-register transcription.',rid))
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'legitimation',r['legitimation_date_literal'],date,'day','Gregorian (assumed)','Voloshcha (register context)','Voloshcha',None,rid))
   if r.get('supplemental_ceremony_date'):
    date=r['supplemental_ceremony_date'];assert date[:4]<='1906';eid=uid(rid+':supplemental_baptismal_ceremony');events['supplemental_baptismal_ceremony']=eid
    field(rid,'supplemental_ceremony_literal',r['supplemental_ceremony_literal'],date,'Subsequent baptismal ceremonies, distinct from original water-only baptism.')
    c.execute("UPDATE record_field SET value_normalized=?,notes=? WHERE record_id=? AND field_key='supplemental_ceremony_literal'",(date,'Subsequent baptismal ceremonies, distinct from original water-only baptism.',rid))
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'supplemental_baptismal_ceremony',r['supplemental_ceremony_literal'],date,'day','Gregorian (assumed)','Voloshcha (register context)','Voloshcha',None,rid))
   # Child surname alias inferred from explicitly named father, or mother only when father field blank.
   people={}
   for key,role in roles.items():
    name=r.get(key)
    if not name and key=='child' and stillborn:name='[name not recorded]'
    if not name:continue
    pid=uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31T00:00:00Z','provisional'))
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',None,'Source reading qualified; roles as recorded.'))
    actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0];people[key]=actual
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as-written'),actual,oid,name,'Latn',None,'as_written','observed',None))
    corrected_name=corrected_caecilia and key in ('mother','maternal_grandfather','maternal_grandmother')
    if corrected_name:
     c.execute('UPDATE observation SET name_as_written=? WHERE id=?',(name,oid))
     c.execute('UPDATE name_form SET name=? WHERE id=?',(name,uid(oid+':as-written')))

    sn=r.get(key+'_proposed_surname') or (surname_token(r.get('father') or r.get('mother') or '') if key=='child' else surname_token(name))
    # Spouse references are not maiden names; only explicit parentage alias allowed.
    norm=None if key=='child' and stillborn else person_name(name,sn)
    if norm:
     for val,script,k in [(norm[0],'Cyrl','canonical_ukrainian'),(norm[1],'Latn','latin_alias')]:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+k),actual,oid,val,script,'uk' if script=='Cyrl' else None,k,'proposed','Search-normalized name; historical spelling retained.'))
      if corrected_name:c.execute('UPDATE name_form SET name=? WHERE id=?',(val,uid(oid+':'+k)))
    if corrected_name and not norm:
     c.execute('DELETE FROM name_form WHERE observation_id=? AND id IN (?,?)',(oid,uid(oid+':canonical_ukrainian'),uid(oid+':latin_alias')))

    kinds=('birth',) if key=='midwife' else ('birth','baptism') if key not in ('godfather','godmother','priest') else ('baptism',)
    if key=='supplemental_ceremony_officiant':kinds=('supplemental_baptismal_ceremony',)
    if key in ('child',) and 'supplemental_baptismal_ceremony' in events:kinds+=('supplemental_baptismal_ceremony',)
    if key in ('child','father','mother') and 'legitimation' in events:kinds+=('legitimation',)
    for kind in kinds:
     if kind in events:c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(events[kind],oid,role))
   for parent,child,pred in [('father','child','father_of'),('mother','child','mother_of'),('paternal_grandfather','father','father_of'),('paternal_grandmother','father','mother_of'),('maternal_grandfather','mother','father_of'),('maternal_grandmother','mother','mother_of')]:
    if parent in people and child in people:
     c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+parent+':'+child),people[parent],pred,people[child],events['birth'],rid,'observed','Relationship explicitly indicated in original parent column; reading qualified.'))
   if 'midwife' in people and 'child' in people:
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':midwife-of'),people['midwife'],'midwife_of',people['child'],events['birth'],rid,'observed','Named midwife. Reading qualified.'))
   if 'baptism' in events:
    if 'priest' in people and 'child' in people:c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':baptized-child'),people['priest'],'baptized_child',people['child'],events['baptism'],rid,'observed','Named officiant. Reading qualified.'))
    if r.get('baptism_by_midwife') and 'midwife' in people:
     oid=uid(rid+':observation:midwife');c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(events['baptism'],oid,'baptizing_midwife'))
     c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':midwife-baptized-child'),people['midwife'],'baptized_child',people['child'],events['baptism'],rid,'observed','Explicit emergency baptism by named midwife, not the signing priest.'))
    for key in ('godfather','godmother'):
     if key in people and 'child' in people:
      c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+key),people[key],key+'_of',people['child'],events['baptism'],rid,'observed','Named baptism sponsor; no biological relationship inferred.'))
   if 'supplemental_baptismal_ceremony' in events and 'supplemental_ceremony_officiant' in people:
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':supplemental-officiant'),people['supplemental_ceremony_officiant'],'officiated_supplemental_ceremony',people['child'],events['supplemental_baptismal_ceremony'],rid,'observed','Supplemental ceremony separately dated and named in original entry.'))
  for r in chronicles:
   rid=uid(img+':'+r['row']);admission=any(e['key']=='religious_admission' for e in r['events'])
   c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'religious_admission' if admission else 'parish_commentary',r['exact_transcription'],'Latn','qualified',r['notes']))
   field(rid,'date_original',r['date_original'],r['date_normalized']);field(rid,'denomination','Roman Catholic community register')
   people={}
   for key,role in [('author','religious_admission_officiant' if admission else 'chronicle_author'),('benefactor','chronicle_benefactor'),('subject','religious_admission_subject'),('witness_1','religious_admission_witness'),('witness_2','religious_admission_witness')]:
    name=r.get(key)
    if not name:continue
    pid=uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31T00:00:00Z','provisional'))
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',None,'Role stated in signed account; no personal participation in each earlier event inferred.'))
    actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
    people[key]=(oid,role)
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as-written'),actual,oid,name,'Latn',None,'as_written','observed',None))
    if key=='author':
     for val,scr,k in [('Іван Кісілевич','Cyrl','canonical_ukrainian'),('Joannes Kisielewicz','Latn','latin_alias')]:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+k),actual,oid,val,scr,'uk' if scr=='Cyrl' else None,k,'proposed','Search alias; original signed name preserved.'))
    elif key=='benefactor':
     for val,scr,k in [('Артур Брюкман','Cyrl','canonical_ukrainian'),('Arthur Brückmann','Latn','latin_alias')]:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+k),actual,oid,val,scr,'uk' if scr=='Cyrl' else None,k,'proposed','Search alias; original uncertain noble title preserved.'))
    elif key in ('subject','witness_2'):
     norm=person_name(name,surname_token(name))
     if norm:
      for val,scr,k in [(norm[0],'Cyrl','canonical_ukrainian'),(norm[1],'Latn','latin_alias')]:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+k),actual,oid,val,scr,'uk' if scr=='Cyrl' else None,k,'proposed','Qualified search alias; original name retained.'))
    field(rid,key,name)
   for e in r['events']:
    date=e['date'];assert date[:4]<='1906' and e['precision'] in ('day','year')
    eid=uid(rid+':event:'+e['key'])
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'religious_admission' if admission else 'parish_commentary',e['literal'],date,e['precision'],'Gregorian (assumed)','Wołoszcza','Voloshcha',None,rid))
    field(rid,e['key'],e['literal'],date,e['description'])
    if e.get('cost_florins') is not None:field(rid,e['key']+'_cost_florins',str(e['cost_florins']),str(e['cost_florins']))
    if e.get('area_literal'):field(rid,e['key']+'_area',e['area_literal'],None,e.get('direction'))
    if e['key'] in ('signed_chronicle','religious_admission'):
     for key,(oid,role) in people.items():c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
 from roman7873_death_annotations import ingest as ingest_death_annotations
 ingest_death_annotations(c,d,uid,URL)
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:c.execute('pragma foreign_keys=ON');ingest(c)
