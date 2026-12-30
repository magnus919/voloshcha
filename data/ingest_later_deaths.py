"""Ingest the 1811–1820 archival *copy* as primary surviving evidence.
A later matching original must be reconciled as a parallel source, not a new event.
"""
import csv, sqlite3, uuid, re
from pathlib import Path
from ingest_births import person_name, surname_token, precision
BASE=Path(__file__).parent
REF='TsDIAL 201/4a/953 — Voloshcha deaths 1811–1820'
TITLE='Copia libri metrices mortuorum, Woloszcza Greek Catholic parish, 1811–1820'
URL='https://archium.tsdial.archives.gov.ua/file-viewer/138212'
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-953-deaths-1811-1820:'+key))
SOURCE=uid('source')
IMAGES={4390:('1012515','d2b367d75590b8183a5f4e3eb4fffa70e31a4bec7bbbba63996ced3da21dc15e',21),4389:('1012523','1cb27f9014af92b8d220605c75c178e673841b9c5cdbcdbb84b2d7c30ffcd68d',52),4388:('1012550','33bb2580f6c47b31fb5cca86668dc854d26ad6bd3f9deb633b05f183f079d2b1',48),4387:('1012500','41fe22e238d43b94d3496e0c807f57d45c14fdf7760acb1866150ca1ea541ef8',49),4386:('1012507','28cd637a1fcf63ae9691417044e895a5a1176a1c8ae0ebe74972edb47a555c32',50),4385:('1012440','b3ceabf5c568ee8931600d2643ec6e884f686b58505445843c23793c62aff05d',25)}
GAP955_IMAGES={4697:('1007280','356b0a638a1b64a962fb0b2149a05deafd9fe55dd846eab3996cf7946a954c31',8),4696:('1007346','03b1cde6ae8b97d0606e98aebad2e3df94af2f33c76c5f0b13e2ee1bd0b134f4',26),4695:('1007359','9ec8851037b2e06a35da32ef90cd4e337a030927d8d602d6e999ea47a8f4713b',12),4687:('1007358','940100c7f74513f8d390c3884e69d55b81875c867800cde13436a64424194c2a',8),4686:('1007309','300e1d27198b646a16d9e4b7ddbaba6959a97b4ede79b1628b51eb944ecf2025',18),4685:('1007277','97bfcc2c468929c438a5894e1e7ae4f5fbdab7599ad8dd292219d38fd52e8b90',8),4675:('1007270','b8c19f3d2998f9a03af89e0f6e5352cfccc8a2cd7812ee3f4a434c3f54c7619a',7),4674:('1007317','f87b84bfa7c1c75ae9ddaa6f900c01c08c99c2225051050ef5677ad225f298f3',23),4672:('1007292','7ada500089193e7783d0e88c71078af668873d94ba743f25048e420c00d5a860',14),4659:('1007327','dda27cbd204fd30a5f7227e1673446037ba29a52f8e08d9999f9d9b1aafe8e0e',9),4658:('1007271','2a37a752d5183a0be114c2c8f5b40696e215ca0d96a22edae4f555eef2ec4c7c',25),4657:('1007260','6c38a51ec7eb55b8a2713c531463f7386a8a8c2ebcc937f4aba80adb3762bab4',29),4655:('1007313','960750eb79a5dd8a4213fa9c50be904e22d8ef93f8d9392ea1439b2142518673',21),4643:('1007307','3d560abf162e455709dd04ec4f6bc5d945472f649f2f74863f0616ec1096ef33',21),4642:('1007304','4c16cec594b27a8b2a42821b124f2b0b95f99f02fb5c96d2f32f3a5a5f409e0b',40),4641:('1007299','b93e616049377d58d5344f4b7060cc70f99e15b70600d89b83bcb514c3339e3f',23),4634:('1007314','7e0cf024f238f13a41eb47ddc7b879ecc2ddcd57977ca5e487f1c92169a070e7',20),4632:('1007366','b0dafa923f6c1e6ada8d546635524ac504e68041fbd75506cfafb45d21074f56',34),4623:('1007264','bae33a7722ce19456eae65a928c488de78cf113537c3618de990da5def14e3d9',9),4624:('1007311','a57c4c3ae1b24bef4f834348b1ab2463a04dcf74f89ef612c470011d7bda6d5e',20),4625:('1007263','327195725c77e24101c25f164e289ff6b8b780f26cab5ec7de6d5b6db23affb1',17),4614:('1007336','8a41a8f0643343da32f244ed282eebcdceecebaaec18a8c46021564908468cf7',11),4613:('1007353','cd0e2f5322b3da240ffa395e857d5a2923b02e6087d7dde53275a00120716bfa',10),4598:('1007262','b77cc7e15d0afd436e7cb55b0dd1999c4ada4cb8d96716190335159b3fc47d10',11),
4599:('1007274','dd3c9a23eecf4552c3aa615888ef2c50f7a001a40a776e44d220131c6def9fa0',20),
4600:('1007279','c0c40c4ad90b124c79c05c7641a82a5d89d50b84ecb3087439d9091df38f7eff',1)}
GAP954_IMAGES={4578: ('1011730', '033fc9b146af0d4100b78efd0e8fb66b166115aba5c53b18af45e85e9dd072ff', 8), 4579: ('1011747', 'cfc332fdd80e84ac70815c9167b9f67cf053dfd6c80ef2ddf49a0b6a2e68406b', 16), 4580: ('1011742', '3e07ab15e379c3b465737a8999137507dd8e72fd6a8f3812c573f6c0faa99773', 16), 4581: ('1011733', 'e00ae8873a94abffcd224d06eacdba3da7c4bb5f044214bbd9b88164cdbbae19', 15), 4582: ('1011710', 'c6f87f9fe94a8f78d54ac01ac40d3daee512dad4a4fdc171486b9eb2ed9bdffd', 8), 4583: ('1011759', '12ef79e75cf2f99306a452a9ba2f90cdb915ff6367012535b41bc111b965d8d9', 16), 4584: ('1011654', 'ca5c0f59681ab16986728884d0563f58c284c78eedc45e88f4643720aa804a4a', 11), 4534: ('1011659', 'ad195363ddae772445c4de54ee3e4255a8750f5c632350fed6fc994bdbd20521', 23), 4548: ('1011741', '59dc48fc2b41f4a94ebda445a764a063f2d440adf76121764234dc9d7d359fdb', 5), 4549: ('1011684', '7ffaedae6ad7de6d31293c72adea72ebe17a262f2300ad9e73236813e504eb09', 18), 4550: ('1011728', 'd5bb1118ae338d5bd8c0ee33599150d2bcc1c4d84422edb411eb6688dec00275', 8), 4508: ('1011669', 'e1b3100efb9c5a531cf2092b1df8e04af89c29553a3ad417e976ad072ec60bf8', 16), 4509: ('1011649', '85174a408b9df06047406bb6bc720b69f6774e518d246f8ff92bc4d5fef09f7f', 5), 4519: ('1011673', 'c5b0dc4f2fa1ae59dcac4824b964b8d95ad58a30ed36b9c73db3b5e8a1d847a7', 12), 4520: ('1011764', '58050521c9dcacd2695dfdb0f308623c2659ee16c8a63e6c5790de4253a4bfe9', 9), 4497: ('1011713', 'ea24c7b29616f2446eeb9a5ee0b8566ffae82623f2ae2f9ffa785e6078eaebd0', 20), 4498: ('1011753', 'e9a24de844a267671dc974fe837b34cc075545ab61f5f8295511208c029c293c', 20), 4499: ('1011682', '3e2e4e9b5e0c65cfe459e3d983b975ba19dbba70a627197b45017646feaa5e4b', 11), 4495: ('1011770', 'b959d89bea2bfd0c4b796a3b27eb965af45cbf58ea2f761609fe06e71d0127b1', 24), 4496: ('1011686', 'f70bd6545436b0ee963b029198845626105820d900781d0273cf351f7527e9f9', 20), 4493: ('1011676', '70e86134449b93caefce5f73a4451bc517dc1bde7686e00205437f73cd69df35', 18), 4494: ('1011695', 'd27256d19c863a5a5ca734d5a406d09c1f75c2b4132f853a5b57da10a574a0d4', 22), 4488: ('1011663', 'db0e9b50a21cea2e323841f4e2e44c2bf8a8862abda6f8626f711e0af15745e4', 10), 4489: ('1011771', 'fc4b9db40179008f225b6d5528335946f9bc5fe1d89301ba51ca06209f3ca540', 21), 4490: ('1011768', '4e4698f011bf8c455e37e6c0d70b2fbb1db82c38b108d36c5fbe89d407de372e', 23), 4491: ('1011726', 'e1b180564b5d92944dbe9420335e99b09b1d142ef3fda338cf1f9e89aa5ff57e', 22), 4492: ('1011734', '2e89f7bc9da45b669d777b7f715862526ad9d56871897512880f3d760fa4d11e', 20)}
def uid954(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,"voloshcha-tsdial-201-4a-954-deaths:"+key))
def uid955(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-955-deaths:'+key))
GAP956_IMAGES={4709: ('1012616', 'c45034e26ef9f8e732fec6e32cd6f9926033c0b5b71e83984fcf32981c86505c', 19), 4710: ('1012643', '340c96ce6b21687e5161a459adeb4ca78d9c952e536309bd74544868d18f136d', 8)}
GAP956_IMAGES.update({4719: ('1012618', 'f7ed63428de0ad39d1bd804fde54092bf78e696144282e99927f7df8d5761105', 17), 4720: ('1012615', 'e06af2963105ea0418eb2d26de19291050bddcda1721eccf7f7fbacadbd15b52', 16)})
GAP956_IMAGES.update({4733: ('1012609', '226814fb1932407041ed9c4bbcecc3a6c20a657b9c2a20c4f78db6fa4b3952ab', 19), 4734: ('1012644', '21555bf260d14aa2e2d6fb23d69ae9c7f26dac0545f0af70fbc72adedc1b48c4', 24)})
def uid956(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-956-deaths:'+key))
def ingest(c,path,img,gap955=False,gap954=False,gap956=False):
 make_uid=uid956 if gap956 else uid954 if gap954 else uid955 if gap955 else uid
 fid,sha,expected=(GAP956_IMAGES if gap956 else GAP954_IMAGES if gap954 else GAP955_IMAGES if gap955 else IMAGES)[img]
 source=make_uid('source');ref='TsDIAL 201/4a/956 — Voloshcha deaths 1888–1899' if gap956 else 'TsDIAL 201/4a/954 — Voloshcha deaths 1831–1842' if gap954 else 'TsDIAL 201/4a/955 — Voloshcha deaths 1843–1851' if gap955 else REF
 title='Woloszcza Greek Catholic parish certified death copy' if gap956 or gap955 or gap954 else TITLE
 source_url='https://archium.tsdial.archives.gov.ua/file-viewer/138215' if gap956 else 'https://archium.tsdial.archives.gov.ua/file-viewer/138213' if gap954 else 'https://archium.tsdial.archives.gov.ua/file-viewer/138214' if gap955 else URL
 pg=make_uid(f'page:{img}');url=source_url+'#file-'+fid
 rows=list(csv.DictReader(path.open(),delimiter='\t'))
 assert len(rows)==expected and len({r['row'] for r in rows})==expected
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(source,ref,title,source_url,None,'certified_copy','Latn','Link only. Surviving archival copy used as primary evidence; no matching original yet established.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,source,f'Image {img}',url,sha,'transcribed',expected,('All visible 1891 Voloshcha death entries; annual serial, house, death and burial dates, exact age units, relationships and cause. Mainych excluded.' if gap956 and 4733<=img<=4734 else 'All visible 1889 Voloshcha death entries; annual serial, house, death and burial dates, exact age units and relationships. Mainych excluded.' if gap956 and img>=4719 else 'All visible 1888 Voloshcha death entries; annual serial, house, death and burial dates, exact age units, named parents and cause. Adjacent Mainych records outside village scope.' if gap956 else '1841 death copy January–February.' if gap954 and img==4578 else '1841 death copy March–June.' if gap954 and img==4579 else '1841 death copy August–September, dysentery.' if gap954 and img==4580 else '1841 death copy September–December, blank remainder.' if gap954 and img==4581 else '1842 death copy January–April.' if gap954 and img==4582 else '1842 death copy April–December.' if gap954 and img==4583 else 'Final 1842 December deaths and signed comparison, literal Kur.' if gap954 and img==4584 else 'Complete surviving 1839 death register, signed comparison.' if gap954 and img==4534 else '1840 death copy first page; late February entry.' if gap954 and img==4548 else '1840 death entries March–December.' if gap954 and img==4549 else '1840 final December deaths and certification; duplicate refilm 4551 excluded.' if gap954 and img==4550 else 'Certified 1836 death entries January–December.' if gap954 and img==4508 else 'Certified 1836 final death rows and comparison certification.' if gap954 and img==4509 else 'Certified 1837 deaths January–April; one ambiguous date preserved.' if gap954 and img==4519 else 'Certified 1837 deaths June–December and comparison certification.' if gap954 and img==4520 else 'Certified 1834 death register, April–November.' if gap954 and img==4497 else '1834 final deaths and 1835 January–July deaths; explicit mother-only infant.' if gap954 and img==4498 else '1835 July–December deaths; last entry and published comparison certification.' if gap954 and img==4499 else 'Certified 1833 deaths January–April.' if gap954 and img==4495 else 'Certified 1833 deaths April–November and early 1834 deaths January–April.' if gap954 and img==4496 else 'Certified 1832 deaths January–July.' if gap954 and img==4493 else 'Certified 1832 deaths August–December and first dated 1833 death on right final row.' if gap954 and img==4494 else 'Certified 1831 death register, exact individual rows; no separate burial column. First page on image 4488 right, last 1831 page image 4492. Twins individually indexed and repeated cause carried forward with literal ditto.' if gap954 else 'Final eight 1851 deaths, original comparison certified; priest and administrator named.' if img==4697 else '26 death entries, February–October 1851; burial and pedigrees recorded.' if img==4696 else 'First twelve January–February 1851 death entries on right; blank marriage form on left.' if img==4695 else 'Final eight 1850 deaths with signed comparison certification; the next annual title is in image 4688.' if img==4687 else 'Eighteen March–September 1850 deaths; explicit burials and pedigrees.' if img==4686 else 'First eight January–March 1850 death entries on right, blank marriage form on left.' if img==4685 else 'Final seven 1849 deaths and signed certification; annual 1850 title on facing page.' if img==4675 else '23 February–October 1849 deaths; late child deaths, separately recorded burial dates.' if img==4674 else 'First 14 January–February 1849 deaths, printed age column; separate dates of death and burial.' if img==4672 else 'Final nine October–December 1848 deaths; signed register comparison below.' if img==4659 else '25 August–October 1848 death entries, multiple sibling and maternal pedigree observations.' if img==4658 else '29 March–August 1848 death rows, including twins in distinct rows.' if img==4657 else 'First 21 January–March 1848 deaths on right, epidemic recurrence and two Terszak sisters at house 163.' if img==4655 else 'Final 21 October–December 1847 deaths, named typhus and epidemic clauses, signed comparison certification.' if img==4643 else '40 April–October 1847 death entries with separate burial dates and contextual pedigrees.' if img==4642 else '1847 death register begins on right, 23 January–April deaths with maternal pedigrees and separate burial dates.' if img==4641 else 'Final 20 July–December 1846 death entries, signed certification and following annual birth title; explicit multigeneration pedigrees.' if img==4634 else '1846 death register begins on right, 34 January–July entries with separately dated burials.' if img==4632 else '1845 death register begins on right, blank birth register on left; nine January–March deaths with separate burial dates.' if img==4623 else 'Twenty March–August 1845 death entries with separately dated burials.' if img==4624 else 'Final seventeen 1845 death entries; final burial dated 2 January 1846; blank remainder.' if img==4625 else '1844 certified death register, title on right, left blank marriage columns; all ten entries include separate death and burial dates.' if img==4613 else 'Final eleven 1844 death entries with separate burial dates, signed parish footer and comparison certification on otherwise blank facing page.' if img==4614 else 'All visible 1843 death rows; title on image 4598 right; image 4600 left ends death register, right begins 1844 births.') if gap955 or gap954 else 'All visible register entries; title on image 4384; precise individual locality not assumed.'))
 for r in rows:
  rid=make_uid(f'{img}:{r["row"]}');eid=make_uid(rid+':death')
  keys=['date_literal','house','name_phrase','religion','sex','age','cause','locality_literal']
  if r.get('burial_literal'):keys.append('burial_literal')
  if gap956 and r.get('serial_number'):keys.append('serial_number')
  for k in ('mother_explicit','maternal_grandfather','maternal_grandmother'):
   if r.get(k):keys.append(k)
  tr=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in keys)
  conf='qualified' if r['notes'] or '[' in tr.replace('[blank]','') else 'clear'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'death',tr,'Latn',conf,r['notes'] or None))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'death',r['date_literal'],r['date_normalized'],precision(r['date_normalized']),'Gregorian (assumed)',r['locality_literal'] or None,'Voloshcha' if gap956 else 'Mainych' if any(v in r['locality_literal'] for v in ('Maynicz','Majnicz','Mainecz','Mainicz')) else ('Zady' if 'Zady' in r['locality_literal'] else 'Voloshcha' if r['locality_literal'] in ('Woloszczensis','e Woloszcza','ex Woloszcza') else 'Voloshcha parish (individual village not established)') if gap955 or gap954 else 'Voloshcha parish (individual village not established)',r['house'] or None,rid))
  for k in keys:
   v=r[k];norm=r['date_normalized'] if k=='date_literal' else r.get('burial_normalized') if k=='burial_literal' else {'M':'male','F':'female'}.get(v) if k=='sex' else None
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,norm,'blank' if not v else 'qualified' if '[' in v else 'clear',None))
  def add(role,name,age=None,surname=None,notes=None):
   pid=make_uid(rid+':person:'+role);oid=make_uid(rid+':observation:'+role)
   c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-28T00:00:00Z','provisional'))
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',age,notes))
   actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(make_uid(oid+'as_written'),actual,oid,name,'Latn',None,'as_written','observed',None))
   n=person_name(name,surname)
   if n:
    for val,script,kind in [(n[0],'Cyrl','canonical_ukrainian'),(n[1],'Latn','latin_alias')]:
     c.execute('INSERT INTO name_form VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,notes=excluded.notes',(make_uid(oid+kind),actual,oid,val,script,'uk',kind,'proposed','Proposed normalization; exact register wording retained.'))
   # Explicit "vel" is a documented surname alternative, not a second person.
   alt=re.fullmatch(r"([A-Za-zÀ-ž]+) ([A-Za-zÀ-ž]+) vel ([A-Za-zÀ-ž]+)",name)
   if alt:
    given,base,alternative=alt.groups()
    aliases=[(given+' '+alternative,'Latn',None)]
    normalized=person_name(given,alternative)
    if normalized:aliases.extend([(normalized[0],'Cyrl','uk'),(normalized[1],'Latn','uk')])
    for val,script,language in sorted(set(aliases),key=lambda x:(x[0],x[1],x[2] or "")):
     c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(make_uid(oid+'vel:'+script+':'+val),actual,oid,val,script,language,'other_alias','proposed','Explicit alternate surname after vel; full literal wording preserved.'))
   return actual
  role=r['related_role'];related=r['related_name']
  surname=r['deceased_surname'] or surname_token(r['deceased'])
  if not surname and role=='father' and related:surname=surname_token(related)
  person=add('deceased',r['deceased'],r['age'] or None,surname)
  if related:
   assert role in ('father','mother','spouse','related')
   other=add(role,related,None,surname_token(related),'Named relation; presence at death not asserted.')
   if 'preceding row' in r['notes']:
    note='Named relation resolved from explicit cross-row reference; father is named in preceding entry. Current entry wording preserved in name_phrase.'
    c.execute('UPDATE observation SET notes=? WHERE id=?',(note,make_uid(rid+':observation:'+role)))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'cross_row_relation_reference',r['name_phrase'],related,'clear',note))
   verb={'father':'father_of','mother':'mother_of','spouse':'spouse_of','related':'related_to'}[role]
   c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(make_uid(rid+':relation'),other,verb,person,eid,rid,'hypothesis' if role=='related' else 'observed',r['notes'] or None))
  mother=other if related and role=='mother' else None
  if r.get('mother_explicit'):
   assert role=='father'
   mother=add('mother',r['mother_explicit'],None,surname_token(r['mother_explicit']),'Explicitly named mother; presence at death not asserted.')
   c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(make_uid(rid+':relation:mother'),mother,'mother_of',person,eid,rid,'observed',None))
  if mother:
   for key,pred in [('maternal_grandfather','father_of'),('maternal_grandmother','mother_of')]:
    if r.get(key):
     grand=add(key+'_reference',r[key],None,surname_token(r[key]),'Explicitly named maternal parent in death record.')
     c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(make_uid(rid+':relation:'+key),grand,pred,mother,eid,rid,'observed',None))
 assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==expected
 return expected
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON')
  for img in IMAGES:print(img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-953-deaths-img{img}.tsv',img))
  for img in GAP956_IMAGES:print('death copy956',img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-956-deaths-img{img}.tsv',img,gap956=True))
  for img in GAP954_IMAGES:print('death copy954',img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-954-deaths-img{img}.tsv',img,gap954=True))
  for img in GAP955_IMAGES:print('death copy955',img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-955-deaths-img{img}.tsv',img,gap955=True))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid955('page:4633'),uid955('source'),'Image 4633','https://archium.tsdial.archives.gov.ua/file-viewer/138214#file-1007302','464c5879b2497726dbfb8b54475c8e1586949402a71e36ec5853c1546b2f2341','non_record',0,'Intentionally refilmed duplicate of Image 4632, no new death or marriage rows.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4384'),SOURCE,'Image 4384',URL+'#file-1012495','26bb420e38a4c272584f39f5198323c83fcd9e90ac473c9e9937c47b42054509','non_record',0,'Right-hand title identifies this as the copy of Woloszcza death registers 1811–1820. Left-hand blank marriage columns; no death records.'))
  c.execute("UPDATE page SET notes=? WHERE id=?",('All 21 entries on left, signed certification below last 28 December 1820 death. Right-hand title begins 1821–1830 birth register copy, not additional deaths.',uid('page:4390')))
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert not c.execute('PRAGMA foreign_key_check').fetchall()
