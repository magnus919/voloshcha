#!/usr/bin/env python3
"""Build the published historical snapshot; never copy private evidence or DB."""
import csv, json, sqlite3, shutil, sys, uuid, re
from pathlib import Path
from html import escape
from collections import defaultdict
from data.ingest_births import S as SURNAME_VARIANTS
BASE=Path(__file__).parent
DB=BASE/'data/voloshcha.sqlite'
from restore import restore
OUT=BASE/'dist'
def resolve_identity_targets(people):
 """Map every UUID to its terminal active identity, failing closed on invalid graphs."""
 byid={p['id']:p for p in people}
 resolved={}
 def resolve(pid):
  path=[]; seen=set()
  while pid not in resolved:
   if pid in seen: raise ValueError(f'Identity redirect cycle: {pid}')
   if pid not in byid: raise ValueError(f'Missing identity target: {pid}')
   seen.add(pid); path.append(pid)
   row=byid[pid]; target=row['redirected_to']
   if row['status']=='redirected':
    if not target: raise ValueError(f'Redirect without target: {pid}')
    pid=target
   else:
    if target: raise ValueError(f'Active identity has redirect target: {pid}')
    resolved[pid]=pid
  for old in path: resolved[old]=resolved[pid]
  return resolved[pid]
 for pid in byid: resolve(pid)
 return resolved
def main():
 restore(DB)
 c=sqlite3.connect(f"file:{DB}?mode=ro",uri=True); c.row_factory=sqlite3.Row
 assert c.execute("PRAGMA integrity_check").fetchone()[0]=='ok'
 assert not c.execute("PRAGMA foreign_key_check").fetchall()
 def rows(q):return [dict(r) for r in c.execute(q)]
 # Personal historical records remain restricted to 1906 or earlier. Strictly identified aggregate returns and public estate reports are personless exceptions. Do not ship the working DB.
 from data.ingest_wig_maps import MAPS
 wig_citations={(m[1],m[3]) for m in MAPS}
 events=rows("SELECT e.*,r.page_id,r.row_locator,r.confidence,r.notes record_notes,p.canonical_url citation,s.archive_ref,s.title source_title FROM event e JOIN record r ON r.id=e.source_record_id JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id WHERE substr(e.date_normalized,1,4) BETWEEN '1400' AND '1906' OR (e.date_normalized IS NULL AND EXISTS (SELECT 1 FROM event dated WHERE dated.source_record_id=e.source_record_id AND substr(dated.date_normalized,1,4) BETWEEN '1400' AND '1906')) OR (((s.archive_ref='1921 Polish census gazetteer — Lwowskie, Sambor district, Voloshcha' AND ((e.event_type='population_census' AND r.record_type='population_census' AND e.date_normalized='1921-09-30' AND r.row_locator='Powiat Sambor 22, gmina row 85') OR (e.event_type='estate_subdivision_report' AND r.record_type='estate_subdivision_report' AND e.date_normalized='1924' AND r.row_locator='Footnote * under manorial areas'))) OR (s.archive_ref='1918 Jan Bigo gazetteer — 1910 Voloshcha population' AND e.event_type='population_census' AND r.record_type='population_census' AND e.date_normalized='1910' AND r.row_locator='Wołoszcza i Zady population excerpt') OR (s.archive_ref='Gazeta Lwowska 1909 nr.162 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1909-07-17' AND r.row_locator='Sambor district — Wąglik — local excerpt') OR (s.archive_ref='Małopolskie Towarzystwo Rolnicze 1922 — aggregate agricultural circles' AND e.event_type='agricultural_association_directory' AND r.record_type='agricultural_association_directory' AND e.date_normalized='1921-12-31' AND r.row_locator IN ('Okręg Sambor, Kółko rolnicze, entry 40','Okręg Sambor, Kółko rolnicze, entry 41')) OR (s.archive_ref='Gazeta Lwowska 1910 nr.253 — aggregate fiscal auction notice' AND e.event_type='fiscal_auction_notice' AND r.record_type='fiscal_auction_notice' AND e.date_normalized='1910-10-29' AND r.row_locator='Sambor fiscal notice L.34.738/10, row 2') OR (s.archive_ref='Gazeta Lwowska 1912 nr.234 — aggregate fiscal auction notice' AND e.event_type='fiscal_auction_notice' AND r.record_type='fiscal_auction_notice' AND e.date_normalized='1912-09-30' AND r.row_locator IN ('Sambor fiscal notice L.30733/912, row 1','Sambor fiscal notice L.30733/912, row 10')) OR (s.archive_ref='Gazeta Lwowska 1911 nr.172 — aggregate medical district notice' AND e.event_type='medical_district_notice' AND r.record_type='medical_district_notice' AND e.date_normalized='1911-07-22' AND r.row_locator='Sambor district physician vacancy L.2952 — local excerpt' ) OR (s.archive_ref='WIG 1:25,000 P50-S37-H — 1933' AND e.event_type='historical_topographic_map' AND r.record_type='historical_topographic_map' AND e.date_normalized='1933' AND r.row_locator='Wołoszcza — northern detailed sheet') OR (s.archive_ref='WIG 1:100,000 P51 S37 DROHOBYCZ — 1934' AND e.event_type='historical_topographic_map' AND r.record_type='historical_topographic_map' AND e.date_normalized='1934' AND r.row_locator='Wołoszcza and Zady — southern tactical sheet') OR (s.archive_ref='WIG 1:100,000 P50 S37 RUDKI — 1935' AND e.event_type='historical_topographic_map' AND r.record_type='historical_topographic_map' AND e.date_normalized='1935' AND r.row_locator='Wołoszcza — printed settlement count') OR (s.archive_ref='1910 official landholding supplement — Wołoszcza estates' AND e.event_type='estate_directory' AND r.record_type='estate_directory' AND e.date_normalized='1908-12-31' AND r.row_locator IN ('Wołoszcza — 1904–1908 registered holder change','Wołoszcza, Zady — 1904–1908 registered holder change','Wołoszcza, Zapotok — 1904–1908 registered holder change')) OR (s.archive_ref='Gazeta Lwowska 1914 nr.106 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1914-05-09' AND r.row_locator='Sambor district — Świerzb u koni — local excerpt') OR (s.archive_ref='Gazeta Lwowska 1914 nr.113 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1914-05-16' AND r.row_locator='Sambor district — Wąglik — local excerpt') OR (s.archive_ref='Gazeta Lwowska 1914 nr.117 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1914-05-23' AND r.row_locator='Sambor district — Świerzb u koni — local excerpt') OR (s.archive_ref='Gazeta Lwowska 1914 nr.123 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1914-05-30' AND r.row_locator='Sambor district — Świerzb u koni — local excerpt') OR (s.archive_ref='Gazeta Lwowska 1914 nr.128 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1914-06-06' AND r.row_locator='Sambor district — Świerzb u koni — local excerpt') OR (s.archive_ref='Gazeta Lwowska 1914 nr.139 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1914-06-20' AND r.row_locator='Sambor district — Świerzb u koni — local excerpt') OR (s.archive_ref='Gazeta Lwowska 1917 nr.249 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1917-10-27' AND r.row_locator='Sambor district — Pryszczyca — local excerpt') OR (s.archive_ref='Gazeta Lwowska 1914 nr.133 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1914-06-13' AND r.row_locator='Sambor district — Świerzb u koni — local excerpt') OR (s.archive_ref='Gazeta Lwowska 1913 nr.166 — aggregate veterinary report' AND e.event_type='livestock_disease_report' AND r.record_type='livestock_disease_report' AND e.date_normalized='1913-07-19' AND r.row_locator='Sambor district — Wąglik — local excerpt') OR (s.archive_ref='Gazeta Samborska 1907 nr.9 — conscription schedule notice' AND e.event_type='conscription_schedule_notice' AND r.record_type='conscription_schedule_notice' AND e.date_normalized='1907-04-05' AND r.row_locator='Tegoroczny pobór wojskowy w Samborze — 5 kwietnia, local excerpt') OR (s.archive_ref='Gazeta Lwowska 1909 nr.220 — aggregate fiscal auction notice' AND e.event_type='fiscal_auction_notice' AND r.record_type='fiscal_auction_notice' AND e.date_normalized='1909-09-16' AND r.row_locator='Sambor fiscal notice L.29791/09, row 2') OR (s.archive_ref='Dziennik Ustaw 1934 Nr 48 poz. 423 — Wołoszcza administrative change' AND e.event_type='administrative_boundary_change' AND r.record_type='administrative_boundary_change' AND e.date_normalized='1934-06-15' AND r.row_locator='Printed p. 765, § 1–3') OR (s.archive_ref='Dziennik Ustaw 1934 Nr 64 poz. 542 — Wołoszcza administrative change' AND e.event_type='administrative_boundary_change' AND r.record_type='administrative_boundary_change' AND e.date_normalized='1934-08-01' AND r.row_locator='Printed p. 1120, § 1 item 12; § 2') OR (s.archive_ref='1968 History of Cities and Villages of the Ukrainian SSR — Voloshcha aggregate profile' AND e.event_type='historical_village_profile' AND r.record_type='historical_village_profile' AND e.date_normalized='1968' AND r.row_locator='Printed p. 317, left column, Voloshcha entry')) AND NOT EXISTS (SELECT 1 FROM observation o WHERE o.source_record_id=r.id) AND NOT EXISTS (SELECT 1 FROM event_participation ep WHERE ep.event_id=e.id) AND NOT EXISTS (SELECT 1 FROM relationship_assertion ra WHERE ra.record_id=r.id) AND NOT EXISTS (SELECT 1 FROM house_number_observation h WHERE h.record_id=r.id) AND NOT EXISTS (SELECT 1 FROM record_equivalence re WHERE re.original_record_id=r.id OR re.comparison_record_id=r.id))")
 dated_by_record={e['source_record_id']:e['date_normalized'] for e in events if e['event_type']=='birth' and e['date_normalized']}
 for e in events:e['sort_date']=e['date_normalized'] or dated_by_record.get(e['source_record_id'],'')
 eid={e['id'] for e in events}; primary_rids={e['source_record_id'] for e in events}; rids=set(primary_rids)
 # Curated historical copy rows are independently source-addressable but have no second event.
 comparisons=[]
 if c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='record_equivalence'").fetchone():
  comparisons=[r for r in rows('SELECT * FROM record_equivalence') if r['original_record_id'] in primary_rids]
  rids.update(r['comparison_record_id'] for r in comparisons)
  rids.update(r['id'] for r in rows("SELECT r.id FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id WHERE (r.record_type='death_copy' AND s.archive_ref='TsDIAL 201/4a/953 — Voloshcha deaths 1791–1800') OR (r.record_type='marriage_cancelled' AND s.archive_ref='Voloshcha museum 2-19' AND EXISTS (SELECT 1 FROM record_field f WHERE f.record_id=r.id AND f.field_key='date_literal' AND substr(f.value_normalized,1,4) BETWEEN '1400' AND '1906')) OR (r.record_type='birth_parallel' AND EXISTS (SELECT 1 FROM record_field f WHERE f.record_id=r.id AND f.field_key='comparison_status' AND f.verification='uncertain'))"))
 
 obs=[o for o in rows("SELECT o.id,o.source_record_id,o.person_id,ep.role,o.name_as_written,o.source_script,o.age_literal,o.notes,ep.event_id FROM observation o JOIN event_participation ep ON ep.observation_id=o.id") if o['event_id'] in eid]
 pids={o['person_id'] for o in obs}
 all_people=rows("SELECT id,status,redirected_to FROM person")
 terminal=resolve_identity_targets(all_people)
 assert all(terminal[pid]==pid for pid in pids), 'Observations attached to a redirect'
 people=[p for p in all_people if p['id'] in pids]
 redirects={old:canonical for old,canonical in terminal.items() if old!=canonical and canonical in pids}
 decision_evidence=defaultdict(list)
 for r in rows("SELECT decision_id,record_id FROM decision_evidence"):
  decision_evidence[r['decision_id']].append(r['record_id'])
 obs_ids={o['id'] for o in obs}
 decisions=[]
 for d in rows("SELECT id,source_observation_id,candidate_person_id,disposition,reason FROM identity_decision WHERE disposition='accepted'"):
  canonical=terminal[d['candidate_person_id']]
  evidence=decision_evidence[d['id']]
  if canonical not in pids or d['source_observation_id'] not in obs_ids or not evidence or not set(evidence)<=rids: continue
  d['resolved_person_id']=canonical
  d['evidence']=evidence
  decisions.append(d)
 names=[n for n in rows("SELECT person_id,name,script,kind,verification FROM name_form") if n['person_id'] in pids]
 records=[r for r in rows("SELECT r.id,r.page_id,r.record_type,r.exact_transcription,r.source_script,r.confidence,r.notes,p.canonical_url citation,p.locator page_locator,r.row_locator,s.archive_ref,s.title source_title FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id") if r['id'] in rids]
 fields=[f for f in rows("SELECT * FROM record_field") if f['record_id'] in rids]
 house_obs=[o for o in rows('SELECT * FROM house_number_observation') if o['event_id'] in eid]
 hids={o['designation_id'] for o in house_obs}
 houses=[h for h in rows('SELECT * FROM house_designation') if h['id'] in hids]
 edges=[r for r in rows("SELECT subject_person_id,predicate,object_person_id,status,record_id,notes FROM relationship_assertion") if r['subject_person_id'] in pids and r['object_person_id'] in pids and r['record_id'] in rids]
 comparison_by_original=defaultdict(list)
 for x in comparisons:comparison_by_original[x['original_record_id']].append(x['comparison_record_id'])
 for r in records:r['comparison_record_ids']=comparison_by_original[r['id']]
 bynames=defaultdict(list)
 for n in names:bynames[n['person_id']].append(n)
 for p in people:
  ns=bynames[p['id']]
  p['names']=ns
  def preferred(kind,fallback):
   candidates=[n['name'] for n in ns if n['kind']==kind]
   # A surname recovered in a later record should replace a given-name-only
   # display label; preserve existing ordering when already fully named.
   return next((name for name in candidates if len(name.split())>1),candidates[0] if candidates else fallback)
  p['display_name']=preferred('canonical_ukrainian',next((n['name'] for n in ns if n['kind']=='as_written'),'Unknown'))
  p['latin_name']=preferred('latin_alias',next((n['name'] for n in ns if n['kind']=='as_written'),''))
 people.sort(key=lambda p:(p['latin_name'].casefold(),p['id']))
 evmap={e['id']:e for e in events}; recmap={r['id']:r for r in records}; pmap={p['id']:p for p in people}
 byperson=defaultdict(list); byevent=defaultdict(list); byhouse=defaultdict(list); byrecord=defaultdict(list)
 for o in obs: byperson[o['person_id']].append(o); byevent[o['event_id']].append(o)
 for o in house_obs: byhouse[o['designation_id']].append(o)
 for f in fields: byrecord[f['record_id']].append(f)
 # Pre-index graph links once; keep source order and deduplicate self-edge indexing.
 bydecision=defaultdict(list);byedge=defaultdict(list);byclaim=defaultdict(list)
 for decision in decisions:bydecision[decision['resolved_person_id']].append(decision)
 for edge in edges:
  a,b=edge['subject_person_id'],edge['object_person_id']
  byedge[a].append(edge)
  if b!=a:byedge[b].append(edge)
 for field in fields:
  if field['field_key'].startswith('inferred_house_claim_'):
   claim=json.loads(field['value_normalized'])
   byclaim[claim['designation_id']].append((field,claim))

 for p in people:
  p['dates']=sorted({evmap[o['event_id']]['date_normalized'] for o in byperson[p['id']] if evmap[o['event_id']]['date_normalized']})
 for h in houses: h['observation_count']=len(byhouse[h['id']])

 assert len({p['id'] for p in people})==len(people)
 for p in people: uuid.UUID(p['id'])
 # The official AGAD scan gallery is HTTP-only; allow only the verified unit/image pattern.
 for r in records:
  assert r['citation'].startswith('https://') or (r['archive_ref']=='AGAD 1/298/0/-/88 — Voloshcha 1881 certified register' and re.fullmatch(r'http://agadd2\.home\.net\.pl/metrykalia/298/sygn\.%2088/album/slides/1_298_0_0_88_00(?:4[5-9]|5[0-3])\.jpg',r['citation'])) or (r['archive_ref']=='AGAD PL 1/300/1082 — Sambor Jewish births, 1877' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1082/PL_1_300_1082_0009.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1082/PL_1_300_1082_0068.jpg')) or (r['archive_ref']=='AGAD PL 1/300/1081 — Sambor Jewish births, 1862–1876' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1081/PL_1_300_1081_0067.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1081/PL_1_300_1081_0072.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1081/PL_1_300_1081_0084.jpg')) or (r['archive_ref']=='AGAD PL 1/300/1083 — Sambor Jewish births, 1878' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1083/PL_1_300_1083_0024.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1083/PL_1_300_1083_0075.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1083/PL_1_300_1083_0076.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1083/PL_1_300_1083_0078.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1083/PL_1_300_1083_0081.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1083/PL_1_300_1083_0093.jpg')) or (r['archive_ref']=='AGAD PL 1/300/1084 — Sambor Jewish births, 1879' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1084/PL_1_300_1084_0025.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1084/PL_1_300_1084_0052.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1084/PL_1_300_1084_0089.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1084/PL_1_300_1084_0106.jpg')) or (r['archive_ref']=='AGAD PL 1/300/178 — Drohobycz Jewish deaths, 1881' and r['citation']=='http://agadd2.home.net.pl/metrykalia/300_new/album/178/PL_1_300_178_0057.jpg') or (r['archive_ref']=='AGAD PL 1/300/1085 — Sambor Jewish births, 1880' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1085/PL_1_300_1085_0018.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1085/PL_1_300_1085_0021.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1085/PL_1_300_1085_0051.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1085/PL_1_300_1085_0094.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1085/PL_1_300_1085_0105.jpg')) or (r['archive_ref']=='AGAD PL 1/300/1086 — Sambor Jewish births, 1881' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1086/PL_1_300_1086_0010.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1086/PL_1_300_1086_0106.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1086/PL_1_300_1086_0113.jpg')) or (r['archive_ref']=='AGAD PL 1/300/1087 — Sambor Jewish births, 1882' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1087/PL_1_300_1087_0007.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1087/PL_1_300_1087_0009.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1087/PL_1_300_1087_0054.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1087/PL_1_300_1087_0096.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1087/PL_1_300_1087_0103.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1087/PL_1_300_1087_0120.jpg')) or (r['archive_ref']=='AGAD PL 1/300/1088 — Sambor Jewish births, 1883' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1088/PL_1_300_1088_0006.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1088/PL_1_300_1088_0015.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1088/PL_1_300_1088_0033.jpg')) or (r['archive_ref']=='AGAD PL 1/300/1089 — Sambor Jewish births, 1885' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1089/PL_1_300_1089_0072.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1089/PL_1_300_1089_0076.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1089/PL_1_300_1089_0087.jpg')) or (r['archive_ref']=='AGAD PL 1/300/1090 — Sambor Jewish births, 1886' and r['citation'] in ('http://agadd2.home.net.pl/metrykalia/300_new/album/1090/PL_1_300_1090_0010.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1090/PL_1_300_1090_0016.jpg','http://agadd2.home.net.pl/metrykalia/300_new/album/1090/PL_1_300_1090_0053.jpg')) or (r['archive_ref'],r['citation']) in wig_citations,r['citation']
 if OUT.exists():shutil.rmtree(OUT)
 OUT.mkdir()
 shutil.copytree(BASE/'site',OUT,dirs_exist_ok=True)
 dataset={'version':1,'surname_aliases':{k:v[1] for k,v in sorted(SURNAME_VARIANTS.items())},'people':people,'redirects':redirects,'identity_decisions':decisions,'events':events,'observations':obs,'records':records,'record_equivalence':comparisons,'relationships':edges,'fields':fields,'houses':houses,'house_observations':house_obs,'coverage':{'pages':len({r['page_id'] for r in records}),'records':len(records),'primary_records':len(primary_rids),'comparison_records':len(rids-primary_rids),'people':len(people),'reconciled_people':sum(p['status']=='reconciled' for p in people),'merged_uuid_count':len(redirects),'events':len(events),'house_designations':len(houses),'house_number_observations':len(house_obs),'status':'Pilot / work in progress. Selected records; not a complete village transcription.'}}
 (OUT/'data.json').write_text(json.dumps(dataset,ensure_ascii=False,separators=(',',':')))
 # Deterministic static compression; uncompressed graph remains canonical.
 import gzip
 with (OUT/'data.json').open('rb') as source,(OUT/'data.json.gz').open('wb') as raw:
  with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=4) as compressed:
   shutil.copyfileobj(source,compressed)
 (OUT/'coverage.json').write_text(json.dumps(dataset['coverage'],ensure_ascii=False,indent=2)+'\n')
 template=(BASE/'site/index.html').read_text()
 def citation(e):
  r=recmap[e['source_record_id']]
  primary=f"[{r['archive_ref']}; {r['source_title']}; {r['page_locator']}; {r['row_locator']}]({r['citation']})"
  copies=[]
  for rid in r['comparison_record_ids']:
   cr=recmap[rid];copies.append(('earlier transcription: ' if cr['record_type']=='earlier_transcription' else 'parallel register: ' if cr['record_type'].endswith('_parallel') else 'certified copy: ')+f"[{cr['archive_ref']}; {cr['page_locator']}; {cr['row_locator']}]({cr['citation']})")
  return primary+(' · '+', '.join(copies) if copies else '')
 def event_line(e):
  location=', '.join(x for x in (e['locality_normalized'] or e['locality_original'], ('house '+e['house_number_original']) if e['house_number_original'] else None) if x)
  return f"- {e['date_normalized'] or 'Date not recorded'} · {e['event_type']} · {location or 'locality not stated'} · {citation(e)}"
 def write_profile(dest,title,lines):
  dest.mkdir(parents=True,exist_ok=True)
  (dest/'index.html').write_text(template.replace('<title>Voloshcha | Волоща</title>',f'<title>{escape(title)} | Волоща</title>').replace('</head>','<link rel="alternate" type="text/markdown" href="index.md">\n</head>'))
  (dest/'index.md').write_text('\n'.join(lines)+'\n')

 # Persistent, shareable static URL per person; no server-side routing required.
 for p in people:
  dest=OUT/'people'/p['id']
  lines=[f"# {p['display_name']}",f"UUID: {p['id']} · Status: {p['status']}",'','## Names']
  lines.extend(f"- {n['name']} ({n['kind']}; {n['verification']})" for n in p['names'])
  lines+=['','## Events']
  for o in sorted(byperson[p['id']],key=lambda o:evmap[o['event_id']]['sort_date']):
   e=evmap[o['event_id']];lines.append(event_line(e)+f" · role: {o['role']} · as written: {o['name_as_written']}")
  for decision in bydecision[p['id']]:
   lines+=['','## Identity reconciliation',decision['reason']]+[f"- [{recmap[rid]['row_locator']}]({recmap[rid]['citation']})" for rid in decision['evidence']]
  lines+=['','## Relationships']
  for r in byedge[p['id']]:
   other=r['object_person_id'] if r['subject_person_id']==p['id'] else r['subject_person_id'];record=recmap[r['record_id']]
   direction='outgoing' if r['subject_person_id']==p['id'] else 'incoming'
   lines.append(f"- {direction}: {r['predicate']} [{pmap[other]['display_name']}](/people/{other}/index.md) ({r['status']}); [source]({record['citation']})")
  write_profile(dest,p['display_name'],lines)
 for old,canonical in redirects.items():
  dest=OUT/'people'/old
  dest.mkdir(parents=True,exist_ok=True)
  target=f'/people/{canonical}/'
  (dest/'index.html').write_text(f'<!doctype html><meta charset="UTF-8"><meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{target}"><a href="{target}">Reconciled person profile</a>')
  (dest/'index.md').write_text(f'# Reconciled identity\nUUID {old} redirects to [{canonical}]({target}index.md).\n')
 for h in houses:
  title='House number '+h['number_literal']
  lines=[f"# {title}",f"UUID: {h['id']}",f"Recorded locality scope: {h['locality_scope']}",f"Numbering era: {h['numbering_era']}",'','Provisional grouping of recorded number observations; not proof of shared physical building, household, or continuous residence.','','## Recorded events']
  for o in sorted(byhouse[h['id']],key=lambda o:evmap[o['event_id']]['sort_date']):
   e=evmap[o['event_id']];lines.append(event_line(e))
   for participant in byevent[e['id']]:
    pid=participant['person_id'];lines.append(f"  - [{pmap[pid]['display_name']}](/people/{pid}/index.md): {participant['role']}")
  for f,claim in byclaim[h['id']]:
   lines.extend(['','## Probable fire association (inferred)',f["notes"],'','Source citations:'])
   for rid in [f['record_id'],*claim['evidence_record_ids']]:
    r=recmap[rid]
    lines.append(f"- [{r['archive_ref']}, {r['page_locator']}, {r['row_locator']}]({r['citation']})")
  write_profile(OUT/'houses'/h['id'],title,lines)
 for key,table in [('people',people),('events',events),('observations',obs),('relationships',edges),('records',records),('record_equivalence',comparisons),('fields',fields),('houses',houses),('house_observations',house_obs)]:
  flat=[{k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in table]
  if flat:
   with (OUT/f'{key}.csv').open('w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(flat[0]));wr.writeheader();wr.writerows(flat)
 print(json.dumps(dataset['coverage']))
if __name__=='__main__':main()
