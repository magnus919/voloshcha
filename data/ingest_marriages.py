"""Visually transcribed certified Voloshcha marriages, source observation identities kept distinct until review."""
import csv, sqlite3, uuid, re
from pathlib import Path
from ingest_births import person_name,surname_token,surname_guess,precision
BASE=Path(__file__).parent
URL='https://archium.tsdial.archives.gov.ua/file-viewer/138212'
REF='TsDIAL 201/4a/953 — Voloshcha marriages 1791–1800'
TITLE='Extractus ex libris metricalibus copulatorum ab anno 1791 ad 1800 inclusive, Woloszcza Greek Catholic parish'
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-953-marriages:'+key))
IMAGES={
4381:("1012573","8e01f26131e118403fd6de7977adcd8818b3c4c708a129c271de9d3c5c600ecc",13),
4382:("1012569","d0819b2e497229a70fce87b8faba85b7d727eda03ddfea80c5044e45d50a86e5",10),
4380:("1012517","448a6c16187a4ab5dbc9192ad52eb7cd65d0f932a477b5f0dedd6c0e9eb2d12d",21),
4379:("1012488","3248e4ddf41e2596d85d498953237a4bb523551ec41c0e3cf84b38f06e96d3e7",24),
4377:("1012537","4758884a9aaf89c80aeb4ff99d8405ece7a9abbf4adc0653531922a432e6fa11",12),
4378:("1012443","0a29fb1abd48fc94179f44865247e2f443a567c20482779e765cdef2b9ea8030",25),
4339:('1012524','88aee261f8cbd38613d468a085ba52ec0b26cff4cedab89fda5fb17219bdefa6',12),
4340:('1012571','382e516102be90393c094e9f9a53354c25c8553013e1773ff9466950365f43cb',19),
4341:('1012516','b43a23d371f7379fdaa5692a6e9341fbd7ecaa3f45ac6fcae45e4fcd04d5ba3f',20),
4342:('1012499','e8206d15cd48ae8cb1a863d7676145c95341fb1a900b9c7fdc2bc534e354059b',20),
4351:("1012553","8bf1268e6e5ef3381f2b83306a3818ea15de3b1600ba305806fcb401b4dd7f9c",9),
4353:("1012489","5c6c09912152821a0b13959926c47600201dd7b0fe4091a5c95c97e1c3edab90",17),
4354:("1012475","9b0d0108cd4e8833ab8c510baaf5945743724ff7a48e48c2a26b7e5e4650b085",16),
4355:("1012436","c5811ce01fe365879ecaaab827fe82bfc04896a02cdf00d94bd6e798b527e9c3",9),
}
MUSEUM_REF='Voloshcha museum 2-19'
MUSEUM_URL='https://kamenyar.info/wp-content/uploads/2025/01/pdf24_2-19-stysneno.pdf'
MUSEUM_PAGES={
 46:("f8a701e8293d970f52203bc54ff13ecb82328e7bd7c2b903df016c81fc4b1c54",6),
 47:("9f5eff3d46e41579628f3980c17cf80e17e05f2b0c0ad7a097e086842759c4ab",6),
 48:("572e5c32c49cebb7237e1fdc3072b0f996280780e4c19a2a0035b4d74babbfbb",5),
 34:("a901da50c256d5d0ee21b5d23bcf0f647af7e55d44351ae547f4f5c5d08d712a",6),
 35:("8378a7741b5fab7a2177c50d0fbc68c19639b4b31b2881935dd8039e8196b822",8),
 43:("1f25b65a116e04a234cbabc8c9140c07fa876c2f07c3cc4ad5625d0b75cc552f",6),
 44:("149882ae8671f8a7b2d7b8d39eb5ac46851c93e51aba712383fc0518af0ef2a3",5),
 45:("16068ba259aed3611a9fe69a919b7cc305b26e0b1689780c566e95428f2755bd",7),
 40:("afbb79052d0f489d1a164b3b408321fc9fc5a698a5554bce9bfde7262f66311b",5),
 41:("cd44a94591cc832533f7d1a42ac65fd80fc8c67e7974085b8c64f1162b685e6b",6),
 42:("0bd10192b7359888f2f3043c0448447f9523a35ecc0e937a1d3001412409f14b",6),
 37:("cfc0e076d6b0261175e41ac77544f1f62329e8657da5c76444a8fc5c12c38e56",8),
 38:("5064215b3fc6ed8f025dbf90050cf53e833df647bbc3f2be4a987bd7038894d2",6),
 39:("f9d64766ba745539deda7e19a04573b3191560c8093ce2033d81de8d5f8fb95c",6),
 36:("b6eb0c109f7de97475e8d6f60dcfe4879e732b0f8f6a2e1347f55a9fee66bacf",10),
 31:("6f611d0f4793b848e579040aea81b296290d129a6c288108ee07822dd3af55b8",8),
 32:("0fbb46a23a6467f36c72e00c1275d024d6ce349f376eed2209d8842682cd985c",7),
 33:("8272d7183325774f9a9c333ef1f82047d20fa616cd462379cac12942fd82b05a",7),
 28:("eefca84d7139b22ff44034fc4d945802eb740e12e921c4e90eea7f3832bc2e26",8),
 29:("f2c9a996aef4d73867e721f315eecabe791f95f0a6adb4e47b64a7a966acd5b5",7),
 30:("62590e29f7e1c19fa4ce99ac8ffc18c4c0e8f96be21b6b0d87bde928c03d4725",7),
 25:('4fa4cddcee00acd26e357dac420a616ff36278c0d04d1f8e2566d8dd140d35f9',8),
 26:('bdd4f262c82ade078f87ff4c45f2e3f4a51ef440cf1d742159b3452fdf233e02',7),
 27:('561d9b72ac43017065fa084e6979f0e95f50d6973c759b7efb3fb199a7c71ce6',8),

 21:('04ac1570da4f59b7048eb26c68e111c5755678c7c858907b310df4cc6630e486',6),
 22:('1ef08593a39e7df436075e47d6f6b8f6237609c328bcb81d46fb29dd3a410e00',5),
 23:('57191a91538ef96e96a02b7c167f70f868e3744826db8f62615d408ff6a8729c',4),
 24:('3e980ee05045d8f91099c2d907e9a77a17ffecf05b8fbcd79e602f1907daf981',5),

 2:('6a8143a3ecd6161e1ca2840842fb3014dd322ecf87ede7635b424d2f5bc15dfa',2),
 3:('2cab62d30548c94df2e74a19649bd125457a5c77272d24449bb22da706a78d79',3),
 4:('6c61bcc74e45dc238b843b8643236382dd1f6a9289998618058ff7feab19d48f',5),
 5:('3077cde79d731b0009394d546187cf30ecf644af9faf8d4e3024ec5efc69c50a',6),
 6:('91faa6f52fc5cbfc2610ef1ef07b36c02e4364e3d256eb8e7125b3170a6abca6',6),
 7:('107b79bfeb1ebf18a367abf1036fc76a1e1ebf46d07d4824fef2a64ab53ca44e',6),
 8:('29fd4a1b56f38a2753dcc82b3d9f268526c5f77367770104b7031db02b700c5e',10),
 9:('ee390d0040266b85280a64618431d1b90528dc31f9652ea8921cbe213749f188',4),
 10:('a229e2cf3d2808db9348150c84f1de37d5bd3703b8d4b1ff827029a583b098df',6),
 11:('dd50fd26f70811667521ea6733c60c40af837fda36899401fe0088df721464df',6),
 12:('d1bfbe5a8474cfa76a1ff5abb619d9d53b1a8013de0d74d6576c16d596562ed9',5),
 13:('2b27e5f71e6a15941a835444b4e1fb060b46feba2ebfae3e0934be976eb09b57',6),
 14:('5f38f44b39dedd2dfd53a4ef1eb07566c15bfa46019dd03b4f4f7f23b70e4663',6),
 15:('1f0c0aa7fb829cdc1b340b381c4a97b3a6b3e7fa512034517d68bd2c01274b45',6),
 16:('4ac21ecd623f59411f5b059f1321a23baf56685ee7602cce6102bac4b3b6f00f',6),
 17:('0e0b767feff31fc177f1918b0537d6999c1a88fb3ae289b4abe254a3f2f14322',6),
 18:('421c8c0218398a7396d6f46ed8415a12efe9685477ffc6e631dabebf6a5645ac',4),
 19:('a0d362b17856df7641871706f9812f07dc8c4e8401e792c79f56753ef7c15060',5),
 20:('6d12c3eb2aaff4aab43a8048b6b3835bbe32163eaa69458d237064d6803d441d',4),
}
GAP954_REF="TsDIAL 201/4a/954 — Voloshcha marriages 1831–1835"
GAP954_URL="https://archium.tsdial.archives.gov.ua/file-viewer/138213"
GAP954_IMAGES={4479: ('1011704', 'cef89eb8e6b59eda766d71472a7fe393fd4a871c70ef0d4a1357df7655f75f02', 5), 4480: ('1011688', 'bf838040f8272ca5e150a66752f27f5bfaaa61eb83ac0bbab3936d856a54ff03', 10), 4481: ('1011718', '2a4cd12fdec51b7ec1477f36eb098b0e2e614f21fd351d220e5cfb84f643e94b', 9), 4482: ('1011694', 'ea52f26abd7f2df425a9f45b904c55ae3a85ab2134bdcf70f07b563e2a2f18a3', 9), 4483: ('1011743', '243f905a5c4f83633a6093b1b140e15f74a7f9f857f9f30b989a6d285b172169', 10), 4484: ('1011690', '4961eaacfebc02177275dfb68a0c9f0fc13a9057ebea35eca7c7b8fedd3bafeb', 10), 4485: ('1011758', 'd0f18510d381fd04b930a193953cc6af1d82b970605bc9332bff6af23121e66b', 4)}
COPY954_IMAGES={4485: ('1011758', 'd0f18510d381fd04b930a193953cc6af1d82b970605bc9332bff6af23121e66b', 1), 4486: ('1011657', '5ef4f3e9845d51696335d38e1e783c77c2ca20e60f7f598e7ee1c66536697ab7', 4)}
GAP954_TOTAL={4480: 10, 4481: 9, 4482: 9, 4483: 10, 4484: 10, 4485: 5, 4486: 4, 4479: 5}
GAP956_REF='TsDIAL 201/4a/956 — Voloshcha marriages 1888–1899'
GAP956_URL='https://archium.tsdial.archives.gov.ua/file-viewer/138215'
GAP956_IMAGES={4707: ('1012608', '3ea01551588f8a432d67f9ccbee5752e81af50f0ede8bb0dea8cb9058b27ea94', 6), 4708: ('1012605', '6898ef31c06b4213eb21f6cc6dd68b755b4c97d0d2501d2c6c5a8d73a8159c34', 11)}
GAP956_IMAGES.update({4717: ('1012591', '40810edb079aa2ae83176451042a29a127769350556aa56d20926e37574c36ad', 6), 4718: ('1012603', 'b5acff199df506876230570b8d9b4be075ae479bb2d27b521c251c9f3a63c01e', 9)})
GAP956_IMAGES.update({4729: ('1012607', '7f73d79d0d5a25e956b7f8618eb75b2e64cbe5cf1393b4ada3f2865bbb4c1ef9', 6), 4731: ('1012637', '3e9ce686d6976e401bb6e1f425a33605b1cb7ad39f9b168879ac38256973aef2', 10), 4732: ('1012633', 'a1c0aed8746678727309653b5952d48a088e0d8491b8f0da11e16b492df5fba2', 5)})
GAP956_IMAGES.update({4745: ('1012623', '5f9a8057b2b30bc310ddc48a76e6ff1692b1093e69f35fea0f13f4e1dee5c7f4', 5), 4746: ('1012635', 'f0bab467f6c360eebda26d4eae83287d51e0586cd5a68abb0e3400b5ee29a743', 2)})
GAP956_IMAGES.update({4756: ('1012613', 'ddb50dc1136af7d6bf60831f9d4dcd036f6fa4d4bbd59eeb1bc154f9642cf8bf', 5), 4757: ('1012621', '7f150cbb72b47844ed79fb7f71195b756103fcf3ffe7c6edf949390ea2fe7dd7', 14), 4758: ('1012589', '73409cc0ff20b059c666935af395d7954eb3b43062c8f9635dd0b07e5d99e0a2', 7)})
def ingest(c,path,img,museum=False,gap954=False,gap956=False):
 if museum:
  sha,expected=MUSEUM_PAGES[img]
  fileid=None
 elif gap956:fileid,sha,expected=GAP956_IMAGES[img]
 elif gap954:fileid,sha,expected=GAP954_IMAGES[img]
 else:fileid,sha,expected=IMAGES[img]
 later=img>=4351
 third=img>=4377
 sid=uid('source:1811-1820' if third else 'source:1801-following' if later else 'source');pg=uid('page:'+str(img));link=URL+'#file-'+(fileid or '')
 if gap956:
  sid=uid('956:source:marriages');pg=uid('956:marriage-page:'+str(img));link=GAP956_URL+'#file-'+fileid
 if gap954:
  sid=uid('954:source:marriages');pg=uid('954:marriage-page:'+str(img));link=GAP954_URL+'#file-'+fileid
 if museum:
  sid=c.execute('SELECT id FROM source WHERE archive_ref=?',(MUSEUM_REF,)).fetchone()[0]
  pg='e623d6f5-c99b-52f9-8c70-1b2f6977bd5c' if img==47 else uid(f'museum-2-19:page:{img}');link=MUSEUM_URL+f'#page={img}'
 rows=list(csv.DictReader(path.open(),delimiter='\t'))
 assert len(rows)==expected and len({r['row'] for r in rows})==expected
 if museum:
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'PDF page {img}',link,sha,'transcribed',expected,'All visible marriage rows indexed; original named relationships and dual house-number labels preserved. Unclear readings qualified.'))
  if img==47:
   c.execute("UPDATE page SET artifact_sha256=?,status='transcribed',expected_rows=?,notes=? WHERE id=?",(sha,expected,'All visible rows indexed; earlier selected row and its stable IDs retained. Full-page render SHA replaces seed render hash.',pg))
 elif gap956:
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,GAP956_REF,'Voloshcha Greek Catholic parish, Liber copulatorum certified copy',GAP956_URL,None,'certified_copy','Latn','Link only. Surviving certified copy; exact original source roles and separate spouse house numbers.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Image {img}',link,sha,'transcribed',expected,'All visible Voloshcha marriage rows. Adjacent Mainych entries outside village scope.'))
 elif gap954:
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,GAP954_REF,'Woloszcza Greek Catholic parish certified marriage copy',GAP954_URL,None,'certified_copy','Latn','Link only. Surviving archival copy used as primary where earlier original unavailable; overlapping rows linked without duplicate events.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Image {img}',link,sha,'transcribed',GAP954_TOTAL[img],'All visible marriage rows; primary copy before surviving original and parallel citation for overlapping entries.'))
 else:
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,'TsDIAL 201/4a/953 — Voloshcha marriages 1811–1820' if third else REF if not later else 'TsDIAL 201/4a/953 — Voloshcha marriages 1801–1810','Woloszcza Greek Catholic parish marriage register 1811–1820' if third else TITLE if not later else 'Woloszcza Greek Catholic parish marriage register 1801–1810',URL,None,'original' if later else 'certified_copy','Latn','Link only; historical source, exact original wording retained.' if later else 'Link only; historical copy, not independent evidence of original event.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Image {img}',link,sha,'transcribed',expected,'All visible marriage entries indexed; register beginning 1811 on image 4377 right, following title image 4375. Source rows preserve exact spellings, age, marital status, parents and witnesses.' if third else 'All visible marriage entries indexed; later register beginning image 4351 right. Source rows preserve exact spellings, age, marital status, parents and witnesses.' if later else 'All visible marriage entries indexed; title image 4326; certification dated 10 December 1837 on image 4343. Source rows preserve exact spellings, age, marital status, parents and witnesses.'))
 for r in rows:
  rid=uid(f'museum-2-19:{img}:{r["row"]}' if museum else f'956:marriage:{img}:{r["row"]}' if gap956 else f'954:marriage:{img}:{r["row"]}' if gap954 else f'{img}:{r["row"]}');eid=uid(rid+':marriage')
  seed=museum and img==47 and r['row']=='right row 2'
  if seed:
   rid='94cf76a4-aed9-54ac-8235-d81e7139649a';eid='19d18fd1-c5bf-5030-bfae-caafa3e5371f'
  literal_keys=[k for k in r if k not in ('image','row','date_normalized','notes','groom_father','bride_father','groom_mother','bride_mother','groom_prior_spouse','bride_prior_spouse')]
  transcript=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in literal_keys)
  conf='qualified' if r['notes'] or '[' in transcript.replace('[blank]','') else 'clear'
  cancelled=museum and r.get('entry_status')=='crossed_out'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'marriage_cancelled' if cancelled else 'marriage',transcript,'Latn',conf,r['notes'] or None))
  if not cancelled:c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'marriage',r['date_literal'],r['date_normalized'],precision(r['date_normalized']),'Gregorian (assumed)',r['locality_literal'],'Voloshcha' if gap956 else 'Mainych' if gap954 and r['locality_literal']=='Mainycz' else 'Voloshcha parish (individual village not established)',r['house'] or None,rid))
  if seed:
   c.execute('UPDATE record SET exact_transcription=?,notes=?,confidence=? WHERE id=?',(transcript,r['notes'],conf,rid))
   c.execute('UPDATE event SET date_original=?,house_number_original=? WHERE id=?',(r['date_literal'],r['house'],eid))
  for k in literal_keys:
   v=r[k];normalized=r['date_normalized'] if k=='date_literal' else None
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,normalized,'blank' if not v else 'qualified' if '[' in v else 'clear',None))
  if cancelled:continue
  if not museum and img==4354 and r['row']=='right row 7':
   # Correct a visually re-reviewed published house transcription in place.
   c.execute('UPDATE record SET exact_transcription=?,notes=?,confidence=? WHERE id=?',(transcript,r['notes'],conf,rid))
   c.execute('UPDATE event SET house_number_original=? WHERE id=?',(r['house'],eid))
   c.execute("UPDATE record_field SET value_as_written=? WHERE record_id=? AND field_key='house'",(r['house'],rid))
   c.execute("DELETE FROM house_number_observation WHERE event_id=? AND number_literal='81'",(eid,))
  correction_roles=({(22,'right row 1'):('groom','groom_father'),(30,'right row 2'):('groom','groom_father'),(30,'right row 4'):('bride','bride_father','bride_mother'),(32,'left row 3'):('groom',)}.get((img,r['row']),()) if museum else ())
  if correction_roles:
   c.execute('UPDATE record SET exact_transcription=?,notes=?,confidence=? WHERE id=?',(transcript,r['notes'],conf,rid))
   for k in ('groom','bride'):
    if k in correction_roles:c.execute("UPDATE record_field SET value_as_written=?,verification=? WHERE record_id=? AND field_key=?",(r[k],'qualified' if '[' in r[k] else 'clear',rid,k))
  original_pids={}
  def add(role,key,raw,age=None,surname=None,notes=None):
   if not raw:return None
   pid=uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
   # The original pilot selected this marriage before the full page was indexed.
   seed_ids={'bride':'cebf9081-6001-56c8-8717-b10717dce94b','bride-father':'79d07535-25ad-50ec-a299-e946de617fa3','bride-mother':'b956fe15-c5ed-5fb7-9f42-12efd138db8c','groom':'9dae885e-1dee-5284-bd5c-e9e83f8c2c7b','groom-father':'26386994-64e0-591c-bc49-216b514e958c','groom-mother':'ac435969-032d-509a-8aba-807ff5ae90e8','witness-1':'cc16dc19-706b-5cf9-8934-9eee77a32273','witness-2':'3560eee1-e6b4-549f-bc52-a05bfbba32d1'}
   seeded=seed and key in seed_ids
   if seeded:
    oid=seed_ids[key]
    pid=c.execute('SELECT person_id FROM observation WHERE id=? AND source_record_id=?',(oid,rid)).fetchone()[0]
    c.execute('UPDATE observation SET name_as_written=?,age_literal=?,notes=? WHERE id=?',(raw,age or None,notes,oid))
    c.execute("UPDATE name_form SET name=? WHERE observation_id=? AND kind='as_written'",(raw,oid))
   else:
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-28T00:00:00Z','provisional'))
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,'Latn',age or None,notes))
   if role in correction_roles:
    c.execute('UPDATE observation SET name_as_written=? WHERE id=?',(raw,oid))
    c.execute("UPDATE name_form SET name=? WHERE observation_id=? AND kind='as_written'",(raw,oid))
   actual,existing_role=c.execute('SELECT person_id,role FROM observation WHERE id=?',(oid,)).fetchone()
   assert existing_role==role
   original_pids[actual]=pid
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
   if not seeded:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'as_written'),actual,oid,raw,'Latn',None,'as_written','observed',None))
   normalized=person_name(re.sub(r'^(?:Nobilis|R\.D\.|Dna|A\.R\.D\.)\s+','',raw,flags=re.I) if museum else raw,surname)
   if gap956 and not normalized:
    gen={'cyrilli':'Cyrillus','parasceviae':'Parascevia','joachimi':'Joachimus','bartholomei':'Bartholomeus','pantelimonis':'Pantelemon','herasimi':'Harasimus','justini':'Justinus','eustachii':'Eustachius','juliannae':'Juliana','julianna':'Juliana','irinae':'Irina','theodosiae':'Theodosia','victoriae':'Victoria','constantini':'Constantinus','danielli':'Daniel','mariae':'Maria','annae':'Anna'}
    token=gen.get(raw.split()[0].casefold().rstrip('.,:'))
    if token:normalized=person_name(token,surname)
   if not normalized and museum and img>=21:
    # The register has additional given-name spellings; normalize only these new observations.
    variants={'agripina':('Агрипина','Ahrypyna'),'melania':('Меланія','Melaniia'),'marycia':('Марія','Mariia')}
    given=variants.get(raw.split()[0].lower())
    if given:
     family=surname_guess(surname)
     normalized=tuple(g+(' '+f if f else '') for g,f in zip(given,family or ('','')))
   if not normalized and role in correction_roles:
    c.execute("DELETE FROM name_form WHERE observation_id=? AND kind IN ('canonical_ukrainian','latin_alias')",(oid,))
   if normalized:
    for value,script,kind in [(normalized[0],'Cyrl','canonical_ukrainian'),(normalized[1],'Latn','latin_alias')]:
     c.execute('INSERT INTO name_form VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,notes=excluded.notes',(uid(oid+kind),actual,oid,value,script,'uk',kind,'proposed','Proposed normalization; original marriage phrase retained, surname form does not establish maiden status unless explicitly expressed.'))
   return actual
  def rel(a,verb,b,note=None):
   if a and b and a!=b:
    if seed and c.execute('SELECT 1 FROM relationship_assertion WHERE event_id=? AND subject_person_id=? AND predicate=? AND object_person_id=?',(eid,a,verb,b)).fetchone():return
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+verb+':'+original_pids[a]+':'+original_pids[b]),a,verb,b,eid,rid,'observed',note))
  spouses={}
  for role in ('groom','bride'):
   father=r[role+'_father'];prior=re.search(r'\bvidu[au]s?\s+(.+)',r[role],re.I)
   if not museum and third and r[role+'_status'] in ('Vidua','Viduus') and not prior:
    # The 1812 entry explicitly uses 'uxor' beside the widow mark.
    prior=re.search(r'\buxor\s+(.+)',r[role],re.I)
   prior_raw=r.get(role+'_prior_spouse','') if museum or gap954 or gap956 else r.get(role+'_prior_spouse') or (prior.group(1) if prior else '')
   surname=surname_token(father or (re.sub(r'^Nobilis\s+','',r[role],flags=re.I) if museum else r[role])) if not prior_raw else None
   if (gap956 or (museum and img>=21)) and prior_raw and father:surname=surname_token(father)
   if museum and img>=21 and not surname and r[role].startswith(('R.D. ','Dna ')):surname=surname_token(re.sub(r'^(?:R\.D\.|Dna)\s+','',r[role]))
   spouses[role]=add(role,role,r[role],r[role+'_age'],surname)
   f=add(role+'_father',role+'-father',father,None,surname_token(father),'Explicitly named father in spouse phrase; presence or residence not asserted.')
   rel(f,'father_of',spouses[role],'Explicit paternal name in spouse phrase.')
   mother=r.get(role+'_mother','')
   mother_surname=surname_token(mother)
   if gap956 and len(mother.split())>=4 and mother.split()[1:3]==['de','progenie']:
    mother_surname=mother.split()[3] if mother.split()[3]!='ignota' else None
   if not mother_surname and len(mother.split())==3 and mother.split()[1].casefold() in ('de','z','a'):
    mother_surname=mother.split()[2]
   maternal_grandfather=r.get(role+'_maternal_grandfather','')
   maternal_grandmother=r.get(role+'_maternal_grandmother','')
   if not mother_surname and maternal_grandfather:
    mother_surname=surname_token(maternal_grandfather)
    if not mother_surname and '[given name ' in maternal_grandfather:mother_surname=maternal_grandfather.split()[0]
   m=add(role+'_mother',role+'-mother',mother,None,mother_surname,'Explicitly named mother in spouse phrase; presence or residence not asserted.'+(' Normalized surname may derive from explicitly named father.' if maternal_grandfather else ''))
   # Registers beginning in November 1843 explicitly identify maternal grandparents.
   # They are parents of the stated mother, not the spouses' parents or witnesses.
   for kind,raw,predicate in [('grandfather',maternal_grandfather,'father_of'),('grandmother',maternal_grandmother,'mother_of')]:
    if not raw:continue
    gp=add(role+'_maternal_'+kind+'_reference',role+'-maternal-'+kind,raw,None,surname_token(raw),'Explicitly named parent of spouse’s mother; presence or residence not asserted.')
    rel(gp,predicate,m,'Explicit maternal lineage in spouse phrase.')
   rel(m,'mother_of',spouses[role],'Explicit maternal name in spouse phrase.')
   if prior_raw:
    raw=prior_raw;previous=add(role+'_prior_spouse',role+'-prior-spouse',raw,None,surname_token(raw),'Explicitly named former spouse in widow/widower phrase; presence not asserted.')
    rel(previous,'former_spouse_of',spouses[role],'Named prior spouse of widow/widower; not a parent or participant in this wedding.')
  rel(spouses['groom'],'spouse_of',spouses['bride'])
  if footer:=r.get('marriage_officiant_footer'):
   # Footer pertains to the side of the register; not an individual signature or witness.
   add('marriage_officiant_reference','marriage-officiant-footer',footer.replace('Copulavit ','',1),'',footer.replace('Copulavit ','',1).split()[1],'Named in the register-side marriage officiant footer; no individual signature, residence or parental role asserted.')

  for i in (1,2):
   raw=r[f'witness_{i}'];w=add('witness',f'witness-{i}',raw,None,surname_token(raw))
   # Witness is linked to event by role, not presumed kinship.
   for sp in spouses.values():rel(w,'witness_of',sp)
 assert c.execute('SELECT count(*) FROM record WHERE page_id=?'+(" AND record_type='marriage'" if gap954 or gap956 else ''),(pg,)).fetchone()[0]==expected
 return expected
# Certified 1843 copy: match examined rows to existing original marriage records.
# It is a separately citable source, never another wedding or duplicate person.
COPY955_URL='https://archium.tsdial.archives.gov.ua/file-viewer/138214'
COPY955_REF='TsDIAL 201/4a/955 — Voloshcha marriages 1843–1851'
COPY955_IMAGES={4694:('1007301','de99c91dd312434cca6211b44183a4bc666ff724179d6a499b611b17916ff6a8',6),4693:('1007310','9ea5fc87e9337649036ef6a9cfdce11d62714b57763a71362acd79bcd834950a',4),4684:('1007330','00c06fd1319b6fee1c0e0fccb321381db8e372590892a12f0445200d148dab81',4),4683:('1007364','d9d6dc7e175e4da1cd27753bd2f98fce56ae92eb57dfd272814d6a21b6e4dd07',3),4672:('1007292','7ada500089193e7783d0e88c71078af668873d94ba743f25048e420c00d5a860',4),4671:('1007297','917c975eb128cd5db7a4b0d6560694ec8d67c4a073ac5ba5de3c1bc97b6b12f6',8),4669:('1007362','4fd0690bee8644472b126a5b8653fd62c1dc78a57dbf8aad021966ee03167982',3),4655:('1007313','960750eb79a5dd8a4213fa9c50be904e22d8ef93f8d9392ea1439b2142518673',4),4654:('1007339','cb2829d1b164bd280dd56ef67a4eb868a7927e11c2acb64e67acd7deb267dc98',8),4652:('1007343','c078b385d2330bfe14873db362604b0abe2f89ac2562d2d6382fa9ce8e58750c',4),4640:('1007347','fa681b7d7202b632f7cc3718f6d5389f30be643d47d735222fd579469878ba6d',4),4631:('1007266','642fb1de31b866821793e48fd86d00dfe2554c45bdbceb88068dc4efe8c7b279',5),4632:('1007366','b0dafa923f6c1e6ada8d546635524ac504e68041fbd75506cfafb45d21074f56',3),4612:('1007287','54ac78450d2a40227e603b6a61051fe33e0e52e3fb9a4cf0420cb3b3506e0d1a',5),4611:('1007348','b01765fe771dd9be5faaf46680e356aa2c50b953cc3def2fd756bc381291efcf',3),4595:('1007312','eba478d182dc592c33463126b6c8fb74136b88ac83ee0084523333ab0d4ee4a5',3),
4596:('1007344','57844f979c2fe2cd939bf2fb86537277ed904fde855e1fec4a64111101399384',5),
4597:('1007361','0462ff3517b35ce6ee36edbaf9a18103bf78cb40a24735a0910c73494d4c6693',4)}
def ingest_copy955(c,img):
 fid,sha,n=COPY955_IMAGES[img]
 sid=uid('955:source:marriage-copy');pg=uid('955:page:'+str(img));url=COPY955_URL+'#file-'+fid
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,COPY955_REF,'Woloszcza Greek Catholic parish certified marriage copy',COPY955_URL,None,'certified_copy','Latn','Link only; historical copy, independence not asserted.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Image {img}',url,sha,'transcribed',n,'All visible marriage rows visually compared with surviving school museum original; variant readings retained.'))
 rows=list(csv.DictReader((BASE/'comparisons'/f'tsdial-201-4a-955-marriages-img{img}.tsv').open(),delimiter='\t'))
 assert len(rows)==n and len({r['row'] for r in rows})==n
 for r in rows:
  oid=uid(f'museum-2-19:{r["original_page"]}:{r["original_row"]}')
  e=c.execute("SELECT date_normalized FROM event WHERE source_record_id=? AND event_type='marriage'",(oid,)).fetchone()
  assert e and e[0]==(r.get('original_date_normalized') or r['date_normalized']),(r,e)
  rid=uid(f'955:copy:{img}:{r["row"]}')
  fields=[k for k in r if k not in ('image','row','original_page','original_row','date_normalized','original_date_normalized','notes')]
  tr=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in fields)
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'marriage_parallel',tr,'Latn','qualified',r['notes']))
  for k in fields:
   v=r[k];c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,r['date_normalized'] if k=='date_literal' else None,'blank' if not v else 'qualified' if '[' in v else 'clear',None))
  c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,oid,'certified_copy_of',r['notes']))
  k='comparison_copy_'+str(img)+'_'+r['row'].replace(' ','_')
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(oid,k,f'{COPY955_REF}; Image {img}; {r["row"]}',url,'qualified','Certified copy entry; '+tr+' | '+r['notes']))
 assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==n
 return n
COPY954_LATE_REF="TsDIAL 201/4a/954 — Voloshcha marriages 1836–1842"
COPY954_LATE_IMAGES={4505: ('1011678', '2f6bbc16ed495d2ecd5a3542091cf29305c12a241cbf71b1a8832f61fea341f7', 2), 4506: ('1011709', 'b63680d1c5fb9cf07d1765016c01a42eee92b04868e127791c5d49c5ed0a89b7', 5), 4515: ('1011692', '852c37e1ab2653410c9963935b7190e77a504861af769155aaa06bd46a4f0d47', 4), 4516: ('1011685', '0d66df97feb98cf84ad7241642142fad2f02099564b2a32e90764967ecd60dc0', 7), 4517: ('1011727', 'f411122289c016d0ac63be58592de72a3ff6b238f30c7ceb531d9b6a236aaa73', 1), 4531: ('1011723', 'af2597e35ace3ef341d77f0cabe77332b3c331dc10af34e4f1c3cc59ee067fc4', 2), 4532: ('1011647', '58e98507923136ed8eaf952e66aba1774d4fed9058e41acfe902b8500bb42533', 9), 4545: ('1011745', 'c12abde46837958fdc039570d6f6b08311186e6c34a4e0df124a4f8ab5c61a28', 3), 4546: ('1011701', '58260ccf6ac7f6a2c3d56d1ed1d6f4bb471253c3e795a13fe890e937ca150a53', 5), 4570: ('1011667', 'e8b1f99624f857ed154511a46c52692f26c85de81bdef9c257c65f840b2902c2', 3), 4571: ('1011711', '497b2e858f872322eb0baacf9664ca222d6318fc9bda363358458b4f6e2cc455', 6), 4572: ('1011749', 'b574c67106ef095ebfd072c6337b9cce3c2dff6bcd753f51d5c658efda24b105', 6), 4573: ('1011651', '68afdfae38d6bba13fd1b7e7fe79ee4d3c6b37bdb5752415a3bbc3cc57000a85', 6), 4574: ('1011655', '86e7c7f7d208caed61a072f7bb8c06d39f8c0719322edbce9b2127f3892b2f93', 6), 4575: ('1011725', 'ec4d4f70f8ca3fff9e4fded034b24ea0d7290eb00adb488b2007a5aa6aca563c', 6), 4576: ('1011697', '89c82e633a244c598c714aa71a62ab83b54a79ba50c28c5eb142cfb19e8fd462', 2)}
def ingest_copy954(c,img):
 late=img in COPY954_LATE_IMAGES
 fid,sha,n=(COPY954_LATE_IMAGES if late else COPY954_IMAGES)[img]
 ref=COPY954_LATE_REF if late else GAP954_REF
 total=n if late else GAP954_TOTAL[img]
 sid=uid('954:source:marriages-late' if late else '954:source:marriages');pg=uid('954:marriage-page:'+str(img));url=GAP954_URL+'#file-'+fid
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,'Woloszcza Greek Catholic parish certified marriage copy',GAP954_URL,None,'certified_copy','Latn','Link only; historical copy, independence not asserted.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Image {img}',url,sha,'transcribed',total,'All visible marriage rows visually compared with surviving school museum original; variant readings retained.'))
 rows=list(csv.DictReader((BASE/'comparisons'/f'tsdial-201-4a-954-marriages-img{img}.tsv').open(),delimiter='\t'))
 assert len(rows)==n and len({r['row'] for r in rows})==n
 for r in rows:
  oid=uid(f'museum-2-19:{r["original_page"]}:{r["original_row"]}')
  e=c.execute("SELECT date_normalized FROM event WHERE source_record_id=? AND event_type='marriage'",(oid,)).fetchone()
  assert e and e[0]==(r.get('original_date_normalized') or r['date_normalized']),(r,e)
  rid=uid(f'954:marriage-copy:{img}:{r["row"]}')
  fields=[k for k in r if k not in ('image','row','original_page','original_row','date_normalized','original_date_normalized','notes')]
  tr=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in fields)
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'marriage_parallel',tr,'Latn','qualified',r['notes']))
  for k in fields:
   v=r[k];c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,r['date_normalized'] if k=='date_literal' else None,'blank' if not v else 'qualified' if '[' in v else 'clear',None))
  c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,oid,'certified_copy_of',r['notes']))
  k='comparison_copy_'+str(img)+'_'+r['row'].replace(' ','_')
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(oid,k,f'{ref}; Image {img}; {r["row"]}',url,'qualified','Certified copy entry; '+tr+' | '+r['notes']))
 assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==total
 return n
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON')
  for img in IMAGES:print(img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-953-marriages-img{img}.tsv',img))
  for pg in MUSEUM_PAGES:print('museum 2-19',pg,ingest(c,BASE/'transcriptions'/f'museum-2-19-marriages-p{pg:02}.tsv',pg,museum=True))
  for img in GAP956_IMAGES:print('marriage primary956',img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-956-marriages-img{img}.tsv',img,gap956=True))
  for img in GAP954_IMAGES:print('marriage primary954',img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-954-marriages-img{img}.tsv',img,gap954=True))
  for img in COPY954_IMAGES:print('marriage copy954',img,ingest_copy954(c,img))
  for img in COPY954_LATE_IMAGES:print('marriage late copy954',img,ingest_copy954(c,img))
  for img in COPY955_IMAGES:print('marriage copy955',img,ingest_copy955(c,img))
  museum_sid=c.execute('SELECT id FROM source WHERE archive_ref=?',(MUSEUM_REF,)).fetchone()[0]
  for img,sha,note in [
   (1,'3baf3448ef294f0e6378a00b9453a44902a2ecb7b7b8f067125f30e2220fb805','Front cover labelled Śluby Tom II, 1835–1862.'),
   (49,'6a82b652af5817f46bd1e7e48b0692383175f4e10e9af9850963479ff40e83df','Sealed German certification dated 11 October 1856 and later handwritten inside-cover note, no wedding entries.'),
   (50,'f9c6b5b37f85260a9d947396e09cc2e94dcdf044ac6ae2936a0f8919d109f6cd','Back cover, no entries.')]:
   c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid(f'museum-2-19:page:{img}'),museum_sid,f'PDF page {img}',MUSEUM_URL+f'#page={img}',sha,'non_record',0,note))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4343'),uid('source'),'Image 4343',URL+'#file-1012548','b8cadf28802cb715c2377f80b94260c03862bda26618b682933ef80be26b86f8','non_record',0,'Left page certification dated 10 December 1837; right page title of separate death register series.'))
  for img,fid,sha,note in [
   (4383,'1012498','e3c02191d89bdedf0b39bed72eab21c6f5e5876a619c14001c8084942aaa1a0d','Intentionally refilmed same spread as image 4382; caption notes scrambled pages, not additional marriage records.'),
   (4384,'1012495','26bb420e38a4c272584f39f5198323c83fcd9e90ac473c9e9937c47b42054509','Blank marriage columns on left; title of death register 1811–1820 on right.')]:
   c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:'+str(img)),uid('source:1811-1820'),'Image '+str(img),URL+'#file-'+fid,sha,'non_record',0,note))
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert not c.execute('PRAGMA foreign_key_check').fetchall()
