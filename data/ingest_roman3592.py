"""Voloshcha Roman Catholic marriage and death register, original scans, historical cutoff."""
import json,sqlite3,uuid,re
from pathlib import Path
from ingest_births import person_name,surname_token
BASE=Path(__file__).resolve().parent
URL='https://archium.tsdial.archives.gov.ua/file-viewer/230907'
REF='TsDIAL 618/2/3592 — Voloshcha Roman Catholic marriages and deaths'
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-roman-3592:'+k))
def ingest(c):
 d=json.loads((BASE/'transcriptions/tsdial-618-2-3592-roman.json').read_text())
 sid=uid('source');c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Roman Catholic metropolitan consistory, Lviv, Voloshcha marriage/death register 1871–1944; historical selection through 1906',URL,d['pages']['1']['sha256'],'original','Latn','Original official scans, link only. Later events or annotations beyond 1906 excluded; adjoining villages retained only as named in Voloshcha register context.'))
 for img,meta in d['pages'].items():
  rows=[r for r in d['entries'] if str(r['image'])==img];assert len(rows)==meta['expected_rows']
  pg=uid('page:'+img);link=URL+'#file-'+meta['anchor']
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Image '+img,link,meta['sha256'],meta['status'],meta['expected_rows'],meta['note']))
  for r in rows:
   assert r['date'][:4]<='1906' and r['kind']=='marriage';rid=uid(img+':'+r['row']);eid=uid(rid+':marriage')
   raw={k:v for k,v in r.items() if k not in ('image','row','kind','date','notes') and v is not None}
   c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'marriage',' | '.join(f'{k}: {v}' for k,v in raw.items()),'Latn','qualified',r['notes']))
   # A reinspection of the 1877 original (image 6 right row 1)
   # corrected Rosalia's surname. Refresh this precise published row
   # without regenerating its identity, observation or record UUIDs.
   corrected_herzyk=(img=='6' and r['row']=='right row 1')
   if corrected_herzyk:
    assert rid=='39357b71-32f8-50f5-bb15-51e8e72134c6' and r['bride_mother']=='Rosaliae Herzyk'
    c.execute('UPDATE record SET exact_transcription=?,notes=? WHERE id=?',(' | '.join(f'{k}: {v}' for k,v in raw.items()),r['notes'],rid))
    c.execute("UPDATE record_field SET value_as_written=?,verification='clear' WHERE record_id=? AND field_key='bride_mother'",(r['bride_mother'],rid))
    oid=uid(rid+':observation:bride_mother')
    c.execute('UPDATE observation SET name_as_written=? WHERE id=?',(r['bride_mother'],oid))
    c.execute('UPDATE name_form SET name=? WHERE observation_id=? AND kind=?',(r['bride_mother'],oid,'as_written'))
   # This row's month is clear but the day is ambiguous; normalize month only.
   if img=='13' and r['row']=='left row 2':
    c.execute("UPDATE event SET date_normalized=?,date_precision='month',date_original=? WHERE id=?",(r['date'],r['date_literal'],eid))
    c.execute("UPDATE record_field SET value_normalized=? WHERE record_id=? AND field_key='date_literal'",(r['date'],rid))
   # Distinct spouse house designations have uncertain locality: preserve literal only.
   c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'marriage',r['date_literal'],r['date'],'day' if len(r['date'])==10 else 'month' if len(r['date'])==7 else 'year','Gregorian (assumed)',r['locality_literal'],'Voloshcha parish (individual village not established)',None,rid))
   for k,v in raw.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),r['date'] if k=='date_literal' else r.get('banns_certificate_date') if k=='banns_certificate_literal' else None,'qualified' if '[' in str(v) or k in ('house_literal','locality_literal') else 'clear',None))
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'denomination','Roman Catholic metropolitan consistory register',None,'clear','Individual religion marks and ceremony rite recorded separately where available.'))
   people={};original={}
   roles={k:k for k in ('groom','bride','groom_father','groom_mother','bride_father','bride_mother','bride_prior_spouse','groom_prior_spouse')};roles.update({'witness1':'witness','witness2':'witness','officiant':'marriage_officiant_reference'})
   for key,role in roles.items():
    name=r.get(key)
    if not name:continue
    pid=uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31','provisional'))
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',r.get(key+'_age'),'Named role in original register; surname and locality not inferred from house number.'))
    actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0];people[key]=actual;original[key]=pid
    c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as-written'),actual,oid,name,'Latn',None,'as_written','observed',None))
    # Preserve the witnessed form; use explicitly named father for a
    # bride's birth surname when married or a patronymic feminine suffix.
    clean=re.sub(r'^p\.\s*d\.\s*','',name,flags=re.I)
    surname=surname_token(clean)
    father=r.get(key+'_father','')
    if key in ('groom','bride') and (not surname or r.get(key+'_prior_spouse') or (key=='bride' and surname and surname.casefold().endswith(('owna','onka')))) and '[' not in father:
     surname=surname_token(father) or surname
    normalized=person_name(clean,surname)
    # The original 1900 marriage and paternal consent explicitly give
    # Euphrosina and Rosalia as two given names of the same bride.
    if key=='bride' and r.get('bride_given_alias_literal'):
     form=r['bride_given_alias_literal']
     assert img=='18' and r['row']=='right row 1' and form=='Rosalia Iwanciow' and name=='Euphrosina (Rosalia) Iwanciow'
     c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':explicit-given-alias'),actual,oid,form,'Latn',None,'other_alias','observed','Both given names explicitly stated in original marriage and paternal consent.'))
     normalized=person_name('Euphrosina Iwanciow','Iwanciow')
     alt=person_name(form,'Iwanciow')
     if alt:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':alternate-given-latin'),actual,oid,alt[1],'Latn',None,'latin_alias','proposed','Normalized alternate given-name search form; original alias retained.'))
    explicit_alias=re.search(r'\balias\s+([^\s\[]+)',clean,re.I)
    if explicit_alias:
     form=clean.split()[0]+' '+explicit_alias.group(1)
     c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':explicit-alias'),actual,oid,form,'Latn',None,'other_alias','observed','Alternate surname explicitly stated by the original register; uncertainty retained in full literal.'))
     alt=person_name(clean,explicit_alias.group(1))
     if alt:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':alternate-latin'),actual,oid,alt[1],'Latn',None,'latin_alias','proposed','Normalized search alias, explicit alias preserved in literal.'))
    if normalized:
     for val,script,kind in [(normalized[0],'Cyrl','canonical_ukrainian'),(normalized[1],'Latn','latin_alias')]:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,val,script,'uk' if script=='Cyrl' else None,kind,'proposed','Proposed search normalization; literal source name retained.'))
   # A date of issuance of the written banns certificate is not
   # the wedding date. One physical record may describe both events.
   if bdate:=r.get('banns_certificate_date'):
    assert bdate[:4]<='1906'
    beid=uid(rid+':banns-certificate')
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(beid,'banns_attestation',r['banns_certificate_literal'],bdate,'day','Gregorian (assumed)',r['locality_literal'],'Voloshcha parish (certificate issuing locality not established)',None,rid))
    for role in ('groom','bride'):
     c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(beid,uid(rid+':observation:'+role),role))
   def rel(a,p,b):
    if a in people and b in people and people[a]!=people[b]:c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+a+':'+p+':'+b),people[a],p,people[b],eid,rid,'observed','Explicitly stated relationship in marriage record.'))
   rel('groom','spouse_of','bride')
   if r.get('dispensation_literal'):
    rel('groom','documented_consanguinity_with','bride')
   for key in ('groom','bride'):
    rel(key+'_father','father_of',key);rel(key+'_mother','mother_of',key);rel(key+'_prior_spouse','former_spouse_of',key)
    for w in ('witness1','witness2'):rel(w,'witness_of',key)
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON');ingest(c)
