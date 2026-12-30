"""Regression for redirect A→B→C and evidence survival; never modifies project data."""
import json, shutil, sqlite3, subprocess, sys, tempfile, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import build
from data.reconcile import apply
def test_uid(n):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-regression-fixture:'+n))
A,B,C=[test_uid(n) for n in ('a','b','c')]
def add_fixture(c):
    stamp='2026-12-28T00:00:00Z'
    src=test_uid('source');page=test_uid('page')
    c.execute("INSERT INTO source VALUES(?,?,?,?,?,?,?,?)",(src,'TEST ONLY','Synthetic fixture','https://example.invalid/source',None,'other','Latn','Test only'))
    c.execute("INSERT INTO page VALUES(?,?,?,?,?,?,?,?)",(page,src,'1','https://example.invalid/source',None,'transcribed',3,'Test only'))
    for i,pid in enumerate((A,B,C)):
        r,e,o,n=[test_uid(pid+role) for role in ('record','event','observation','name')]
        date=f'1700-01-0{i+1}'
        c.execute("INSERT INTO person VALUES(?,?,?,NULL)",(pid,stamp,'provisional'))
        c.execute("INSERT INTO record VALUES(?,?,?,?,?,?,?,?)",(r,page,str(i+1),'death','Test-only synthetic citation','Latn','clear',None))
        c.execute("INSERT INTO event VALUES(?,?,?,?,?,?,?,?,?,?)",(e,'death',date,date,'day','Gregorian','Test','Test','999',r))
        c.execute("INSERT INTO observation VALUES(?,?,?,?,?,?,?,?)",(o,r,pid,'father','Test Name','Latn',None,None))
        c.execute("INSERT INTO event_participation VALUES(?,?,?)",(e,o,'father'))
        c.execute("INSERT INTO name_form VALUES(?,?,?,?,?,?,?,?,?)",(n,pid,o,'Test Name','Latn','en','as_written','observed',None))
class Chains(unittest.TestCase):
    def test_chain_and_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            original=(build.DB,build.OUT)
            try:
                build.DB=Path(tmp)/'fixture.sqlite'
                build.OUT=Path(tmp)/'dist'
                shutil.copy2(original[0],build.DB)
                with sqlite3.connect(build.DB) as c:
                    c.execute('PRAGMA foreign_keys=ON')
                    # Synthetic regression only; not a genealogical claim.
                    add_fixture(c)
                    apply(c,B,A,'TEST ONLY: simulated first merge')
                    apply(c,C,B,'TEST ONLY: simulated second merge')
                    expected={r[0] for r in c.execute("SELECT record_id FROM decision_evidence WHERE decision_id IN (SELECT id FROM identity_decision WHERE candidate_person_id IN (?,?))",(B,C))}
                build.main()
                d=json.loads((build.OUT/'data.json').read_text())
                for old in A,B:
                    self.assertEqual(d['redirects'][old],C)
                    self.assertIn('/people/'+C+'/',(build.OUT/'people'/old/'index.html').read_text())
                decisions=[x for x in d['identity_decisions'] if x['resolved_person_id']==C]
                self.assertEqual({x['candidate_person_id'] for x in decisions},{B,C})
                self.assertEqual({rid for x in decisions for rid in x['evidence']},expected)
                self.assertEqual(len({x['source_record_id'] for x in d['observations'] if x['person_id']==C}),3)
                for rid in expected:
                    record=next(r for r in d['records'] if r['id']==rid)
                    self.assertIn(record['citation'],(build.OUT/'people'/C/'index.md').read_text())
                js="""import fs from 'fs';import {indexData} from './site/data-model.js';const d=JSON.parse(fs.readFileSync(process.argv[1]));const ix=indexData(d);const [a,b,c]=process.argv.slice(2);for(const id of [a,b,c]){if(ix.profile(id).id!==c||ix.profile(id).identity_decisions.length!==3||ix.find(id)[0].id!==c)throw Error(id)}"""
                subprocess.run(['node','--input-type=module','-e',js,str(build.OUT/'data.json'),A,B,C],cwd=ROOT,check=True)
            finally:
                build.DB,build.OUT=original
    def test_unreviewed_same_record_merge_rejected(self):
        with sqlite3.connect(':memory:') as c:
            c.executescript((ROOT/'schema.sql').read_text())
            add_fixture(c)
            c.execute('UPDATE observation SET source_record_id=? WHERE person_id=?',(test_uid(A+'record'),B))
            with self.assertRaisesRegex(AssertionError,'Same-record distinct roles need explicit review'):
                apply(c,A,B,'TEST ONLY: unreviewed same-record roles')
    def test_invalid_graphs(self):
        def person(id,target=None,status='redirected'):return dict(id=id,redirected_to=target,status=status)
        for bad in [[person('a','missing')],[person('a','b'),person('b','a')],[person('a')],[person('a','b','provisional'),person('b',None,'reconciled')]]:
            with self.assertRaises(ValueError):build.resolve_identity_targets(bad)
    def test_maria_nechypor_birth_and_marriage(self):
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            maria='f36f8ffc-6641-500d-8b7e-14bb78a3761c'
            self.assertEqual(c.execute("select count(distinct e.event_type) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id=? and e.event_type in ('birth','marriage')",(maria,)).fetchone()[0],2)
            self.assertEqual(c.execute("select count(distinct locator) from page where locator in ('Image 4383','Image 4384') and status='non_record'").fetchone()[0],2)
    def test_later_deaths_primary_and_family(self):
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            self.assertEqual(c.execute("select count(*) from record r join page p on p.id=r.page_id join source s on s.id=p.source_id where s.archive_ref='TsDIAL 201/4a/953 — Voloshcha deaths 1811–1820' and p.locator='Image 4385' and r.record_type='death'").fetchone()[0],25)
            self.assertEqual(c.execute("select count(distinct e.event_type) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='d3ff8364-1ee8-56dd-b996-12236cb53320' and e.event_type in ('birth','death','marriage')").fetchone()[0],3)
            self.assertEqual(c.execute("select count(distinct e.event_type) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='6f0a7ac3-7276-5801-8a1f-91ca642127a0' and e.event_type in ('birth','death')").fetchone()[0],2)
    def test_1812_death_reconciliations(self):
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            self.assertEqual(c.execute("select count(*) from record r join page p on p.id=r.page_id join source s on s.id=p.source_id where s.archive_ref='TsDIAL 201/4a/953 — Voloshcha deaths 1811–1820' and p.locator='Image 4386'").fetchone()[0],50)
            for pid in ('34693053-e6c4-5e04-86b8-d84065135761','c7d148d1-57cf-559b-9f10-9f6e69df11dc','6ad6a3a4-d7ea-5f84-b7eb-5e55dbb65615','c2cb7a28-b765-56fa-917a-076fa9801e8a'):
                self.assertEqual(c.execute("select count(distinct e.event_type) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id=? and e.event_type in ('birth','death')",(pid,)).fetchone()[0],2)
            self.assertEqual(c.execute("select count(distinct e.id) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='3f081ead-7777-5972-9f65-9891e797f9dc' and o.role='father' and e.event_type='death'").fetchone()[0],6)
    def test_1813_1815_deaths_and_aliases(self):
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            self.assertEqual(c.execute("select count(*) from record r join page p on p.id=r.page_id join source s on s.id=p.source_id where s.archive_ref='TsDIAL 201/4a/953 — Voloshcha deaths 1811–1820' and p.locator='Image 4387'").fetchone()[0],49)
            for pid,types in [('502ba003-146c-5601-acda-be882bb13742',('birth','death')),('cd44ac73-5da6-5305-a425-0742b095a4a4',('birth','death')),('4540866d-44a4-530b-85b5-9c4e1a66caf5',('birth','marriage'))]:
                self.assertEqual(c.execute("select count(distinct e.event_type) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id=? and e.event_type in (?,?)",(pid,*types)).fetchone()[0],2)
            self.assertEqual(c.execute("select count(distinct e.id) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='35f273a0-1c5b-5794-9be2-149539eeb112' and o.role='groom' and e.event_type='marriage'").fetchone()[0],2)
            self.assertEqual(c.execute("select count(*) from name_form where kind='other_alias' and name in ('Petro Dydycz','Anna Paryjka')").fetchone()[0],2)
            self.assertEqual(c.execute("select date_precision from event e join record r on r.id=e.source_record_id join page p on p.id=r.page_id where p.locator='Image 4387' and r.row_locator='left row 1'").fetchone()[0],'month')
    def test_1816_1817_death_household_links(self):
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            self.assertEqual(c.execute("select count(*) from record r join page p on p.id=r.page_id join source s on s.id=p.source_id where s.archive_ref='TsDIAL 201/4a/953 — Voloshcha deaths 1811–1820' and p.locator='Image 4388'").fetchone()[0],48)
            self.assertEqual(c.execute("select count(distinct e.id) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='e90e1c90-1a53-5d86-a012-e32f600bfdf1' and e.event_type='death' and o.role='deceased'").fetchone()[0],1)
            self.assertEqual(c.execute("select count(distinct e.id) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='4c2463e5-c0dc-5d07-911c-29c416d4058b' and e.event_type='birth' and o.role='father'").fetchone()[0],6)
            self.assertEqual(c.execute("select count(distinct e.id) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='e2cee653-455f-52f2-b4ce-84896fb2bedf' and e.event_type='death'").fetchone()[0],2)
            self.assertEqual(c.execute("select count(*) from event e join record r on r.id=e.source_record_id join page p on p.id=r.page_id where p.locator='Image 4388' and e.locality_normalized='Mainych'").fetchone()[0],1)
    def test_1811_1820_death_register_complete(self):
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            self.assertEqual(c.execute("select count(*) from record r join page p on p.id=r.page_id join source s on s.id=p.source_id where s.archive_ref='TsDIAL 201/4a/953 — Voloshcha deaths 1811–1820'").fetchone()[0],245)
            self.assertEqual(c.execute("select count(*) from record_field f join record r on r.id=f.record_id join page p on p.id=r.page_id join source s on s.id=p.source_id where f.field_key='cross_row_relation_reference' and s.archive_ref='TsDIAL 201/4a/953 — Voloshcha deaths 1811–1820'").fetchone()[0],2)
            self.assertEqual(c.execute("select count(distinct e.id) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='3f081ead-7777-5972-9f65-9891e797f9dc' and e.event_type='death' and o.role='father'").fetchone()[0],6)
            self.assertEqual(c.execute("select count(distinct e.id) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='4540866d-44a4-530b-85b5-9c4e1a66caf5' and e.event_type='death' and o.role='father' and e.date_normalized<'1821'").fetchone()[0],0)
            self.assertEqual(c.execute("select count(distinct e.id) from observation o join event_participation ep on o.id=ep.observation_id join event e on e.id=ep.event_id where o.person_id='d3938828-5e3b-5106-bfa4-921815000431' and e.event_type='marriage' and o.role='groom'").fetchone()[0],2)
    def test_udiak_withdrawal_preserves_old_decisions(self):
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            young='4540866d-44a4-530b-85b5-9c4e1a66caf5'
            elder='59113ff9-0ec9-595f-9381-11e00fbf8c19'
            for person in (young,elder):
                self.assertEqual(c.execute("select redirected_to from person where id=?",(person,)).fetchone()[0],None)
            self.assertEqual(c.execute("select count(*) from identity_decision where candidate_person_id=? and disposition='superseded'",(young,)).fetchone()[0],8)
            self.assertEqual(c.execute("select count(*) from identity_decision where candidate_person_id=? and disposition='rejected' and supersedes_id is not null",(young,)).fetchone()[0],8)
            self.assertEqual(c.execute("select count(*) from decision_evidence e join identity_decision d on d.id=e.decision_id where d.candidate_person_id=? and d.disposition='rejected' and e.stance='contradicts'",(young,)).fetchone()[0],16)
            for pid in ('dc818d86-1152-55d0-bc76-c8cc4622291d',):
                self.assertEqual(c.execute("select status,redirected_to from person where id=?",(pid,)).fetchone(),('provisional',None))
            self.assertEqual(c.execute("select status,redirected_to from person where id='310f40e0-991f-515b-a866-cd1f9770d5cc'").fetchone(),('redirected','5a83a878-96f4-5eb6-b8f3-2d006411b4d1'))
            self.assertEqual(c.execute("select count(*) from observation where person_id=? and name_as_written='Stephanus Udiak major'",(elder,)).fetchone()[0],1)
    def test_museum_volume_2_22_complete(self):
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            self.assertEqual(c.execute("select count(*) from page p join source s on s.id=p.source_id where s.archive_ref='Voloshcha school museum 2-22'").fetchone()[0],52)
            self.assertEqual(c.execute("select count(*) from record r join page p on p.id=r.page_id join source s on s.id=p.source_id where s.archive_ref='Voloshcha school museum 2-22'").fetchone()[0],659)
            self.assertEqual(c.execute("select count(*) from record r join page p on p.id=r.page_id join source s on s.id=p.source_id where s.archive_ref='TsDIAL 201/4a/953 — Voloshcha births 1821–1830 parallel register'").fetchone()[0],489)
            self.assertEqual(c.execute("select count(*) from record r join page p on p.id=r.page_id join source s on s.id=p.source_id where s.archive_ref='TsDIAL 201/4a/954 — Voloshcha births 1831–1835 parallel register'").fetchone()[0],236)
    def test_no_postmortem_life_events(self):
        # Births shortly after a father's death can be legitimate. Active
        # participation after death cannot; unknown/partial dates stay unjudged.
        from datetime import date
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            known_deaths={pid:d for pid,d in c.execute("SELECT o.person_id,e.date_normalized FROM event e JOIN event_participation ep ON ep.event_id=e.id JOIN observation o ON o.id=ep.observation_id WHERE e.event_type='death' AND o.role='deceased'") if d and len(d)==10}
            conflicts=[]
            for pid,d,kind,role in c.execute("SELECT o.person_id,e.date_normalized,e.event_type,o.role FROM event e JOIN event_participation ep ON ep.event_id=e.id JOIN observation o ON o.id=ep.observation_id WHERE e.event_type IN ('birth','baptism','marriage')"):
                death=known_deaths.get(pid)
                if not death or not d or len(d)!=10 or d<=death:
                    continue
                try:
                    days=(date.fromisoformat(d)-date.fromisoformat(death)).days
                except ValueError:
                    continue
                if role in ('mother','child','groom','bride','godfather','godmother','witness','midwife') or (role=='father' and kind=='birth' and days>280):
                    conflicts.append((pid,death,d,kind,role))
            self.assertFalse(conflicts,conflicts)
            first='eb449ae1-c9dd-51e4-9be2-d4b47af32934'
            second='5dcf8f63-9675-5fe6-aa83-fd3d27b6a1eb'
            self.assertEqual(c.execute("SELECT count(*) FROM identity_decision WHERE candidate_person_id=? AND disposition='superseded'",(first,)).fetchone()[0],4)
            self.assertEqual(c.execute("SELECT count(*) FROM identity_decision WHERE candidate_person_id=? AND disposition='rejected' AND supersedes_id IS NOT NULL",(first,)).fetchone()[0],4)
            self.assertEqual(known_deaths[first],'1808-04-15')
            self.assertEqual(known_deaths[second],'1825-07-27')

    def test_complete_original_death_volume(self):
        with sqlite3.connect(ROOT/'data/voloshcha.sqlite') as c:
            pages=c.execute("SELECT p.locator,p.status,p.expected_rows,count(r.id) FROM page p JOIN source s ON p.source_id=s.id LEFT JOIN record r ON r.page_id=p.id WHERE s.archive_ref='Voloshcha school museum 2-18' GROUP BY p.id").fetchall()
            self.assertEqual(len(pages),55)
            self.assertEqual({p[0] for p in pages},{f'PDF page {n}' for n in range(1,56)})
            self.assertEqual(sum(p[3] for p in pages),952)
            self.assertEqual(sum(p[1]=='non_record' for p in pages),6)
            self.assertTrue(all(p[1] in ('non_record','transcribed') and p[2]==p[3] for p in pages))
            self.assertEqual(c.execute("SELECT max(e.date_normalized) FROM event e JOIN record r ON r.id=e.source_record_id JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id WHERE s.archive_ref='Voloshcha school museum 2-18' AND e.event_type='death'").fetchone()[0],'1827-05-22')

if __name__=='__main__':unittest.main()
