"""Visually matched archival births; parallel rows cite the same events, not new people."""
import csv, sqlite3, uuid
from pathlib import Path
from ingest_births import uid as birth_uid, precision, museum_birth_record_id
BASE=Path(__file__).parent
URL='https://archium.tsdial.archives.gov.ua/file-viewer/138212'
REF='TsDIAL 201/4a/953 — Voloshcha births 1808–1810 parallel register'
TITLE='Woloszcza Greek Catholic parish parallel birth and baptism register'
IMAGES={
4561:("1011665","40655c9f50445cb9ec1983f13d3465e18940904252677d608ab28151ee4c23ea",8),
4562:("1011702","9f8d07379bbcded3db4f7b030f69d94962f5d979a55c167351f9c1fdbd5cc069",3),
4558:("1011658","722d0f69dbb8ee6818a4f153ad3c0efeff5dca0f5fec0af31711e8a86f4becc9",8),
4559:("1011760","c0fec6f0fb7f87256f312d6cff67aef461ba5c03885fb0218489e7fdf942dccb",6),
4560:("1011653","12c1e85f9f5ba9371b8e5a73ece0e168a738caa7793e69092170e79e26d2ed1a",4),
4554:("1011721","dd070022062135479e1d5bf44782a2cad2c310e2ff454ed80ba60b3ef756b406",6),
4555:("1011679","63ec59708530a60c71b1bd4eb0810dd9682708e12acd9b14a268e32632d91cd7",6),
4556:("1011737","2d391aea87f46b2784afd12fdfbffc07c4b70fb3aa080764fee676eccd0cf9da",6),
4557:("1011707","95a2934460fb4c84e6953dc7ab74a1ae60a2bd136bf5f34cb9aab5df5b745b91",8),
4552:("1011677","dda921f2bacae64a5c1848300e01354b532e7bc44fb9135689401358268b616f",3),
4553:("1011769","5d27c032ecc48c449ce9c49c99abeecd8adab50ebd952450fbaf10a48196c4a2",6),
4541:("1011675","185e9d4ffecbffaa9397f466c1323e2ffa644962a66a2218d2c7ed814b151488",8),
4542:("1011736","b5087564032239aa818cac782c82ed4ba935ef0e884626965f815c39d098d7df",3),
4543:("1011674","388caa5a0d8347ecf1041aa813255a566398015557217dea05e245944f34e869",2),
4539:("1011705","39a7df277acc5198564fd220981aa13b2ffad0cd0b3b22750b1225c8c8cefc8b",8),
4540:("1011681","cf5f2c710aa566bf6acdc994dd9b37bb04464187a1eb527ff00af5c985fad25e",8),
4536:("1011666","6b4ddc8741bd86665564deb8a39a65654b42cb8d0351d6955220df140d903b34",2),
4537:("1011755","5ee707909d52501e2b04bc8dd46c443b67438f2a0fd0f641dca837460f6ebf7f",9),
4538:("1011732","d0d7a4888cbe45947e3558a9c6af78f4ca0d2b1d3bb97ed2a4bc1f18fe6ca6e5",8),
4512:("1011729","61ae10202e01db55e44a7cb7d6316d325ac6eb93b8cb142760336b7c78cfcb78",24),
4529:("1011750","85d6d679ae12458a939c7ec62ea1f430cbd8c99eebd1a76d2cde96daadb8036c",13),
4530:("1011739","1862413d2ca7719d58a46b0f2df0b35488674a5b3b6dc83f89d9e9f1a3e113f6",6),
4528:("1011670","7477b3bf6c01a58001c2a0e5524da337d4a7a64f94a60f7344e894e51c15da90",15),
4526:("1011652","d3033d02d216a89b9786609b5071c7663e192c8f886be9ca18cadb525fa712d1",5),
4527:("1011708","71b2205d1c87bf1560fc6eebeda94b4bf4274b43733cfa462cf7b252c555d785",12),
4523:("1011683","6dbf28777635526f2c97e2cfeb2f2ccdc691f368832660f6fa25747fb0852b2e",12),
4524:("1011646","5cdab65b0067611f4f7e2391099bb0c9699b5c067b66102ab9cff26a05d7270e",10),
4521:("1011717","9807ae21b6d3a9a101a89b50eb955564ac20ada7fee3cc8270a8f980ac9aa27e",9),
4522:("1011765","f29c4446b64f89b56bee8fd2d63b225591038bfad971de9c5dbfd50594116fda",14),
4513:("1011706","0d12a8bccda615193bd40a084d2203c8999025f4ce72301820e1d594953e87ac",11),
4511:("1011746","eef8cf196934f26697d266ecb15628e2b0bf04bafe417e02ac52202fd9475918",11),
4502:('1011650','07f05c1d107d295ccfb0b374ee3552df720c80002728ebb0be0db91fb75f087b',34),
4503:('1011664','82bc64637cfdfac9de6135968007e6c6a98a84aa8bce9c43f4112a779262707b',10),
4501:('1011698','0cd502e84f60561b33cd239d210bd2673a32a90e00b778bcadb0e7361694e887',13),
4460:('1011648','c1b6bda33718a346a6341bad45ebe479179222892c12541a631db6a59f53f0a2',6),
4461:('1011756','8afc0d5f1c1f17462f13c30f75cbcca9950beadbcc3c7855a8417a64bb38e98c',14),
4462:('1011668','91727afbf7d9fed94cf02ea6478dd7dc1005f45b4dbdd0e95abb6b01d4a3e138',13),
4463:('1011699','0e89523fbccf421b3835ddfa8431fcc98a7a559f3d278fdecd2dda84b64c1b18',13),
4464:('1011687','d010401321b550c10748d5c1c06c7941d17fc172fa46c6137334fced1ed737f0',14),
4465:('1011766','fdea8171a6032ccffd284cba1a9052b33b7e8f6c9dfedb7fe159c9d8a6c50c68',15),
4466:('1011716','0749738764e2e00b30e70eff5480926a783c24fa081097c725cfc5a224c350fc',14),
4467:('1011680','c49991f6b1ccbc23ed71f4e61443d7ab7b2cc6ce206b25f1c099a4b4f0308583',14),
4468:('1011763','c613eccbb263d43edcee3bae80db1f7617972cdf48a4eb8e0dc2419aacccd3bb',14),
4469:('1011715','fba3c328496bf580f238bba4cfd0d34be1186d42fa5a3dc28c2f82612e9f8967',14),
4470:('1011762','ddabe180903f8927a4219746b1ce7d7286fa97ecd6c41743adb5cbbc7c3fbc6b',15),
4471:('1011689','e228da2bbc2959faab5037a9afdcc4b22628e15320cd1644a6d02eea11559423',12),
4472:('1011754','9c95a36da8644910da00d0c5059047094cb07926f795389b2867846fff959353',1),
4473:('1011656','6843097815bf4aafc466ec8f5ac9d2aa7775688c567eb688f377b534f08d39b7',16),
4474:('1011722','6f6a0a3ed4099b9914c387558fc5a549baf584db4ff6ecc7c1df565daa981ae7',13),
4475:('1011691','264c6d9f93980b2fc943303f0f8f842c5a5ac71d818fafae127e52d20dd4879d',15),
4476:('1011720','7930a5b6833edad7e4f9a2c32943505193a781ffb3c24b6e18ed335d26dbb4e2',13),
4477:('1011662','189954a050d99dff360380115514aa5acf14ae54a6d19c747ade8fa0c2475bd2',6),
4424:('1012556','2ac4318fc32702c348d8b36940aea635804c43254c5a4c2a985869b766d19378',19),
4425:('1012536','5f46af120e044823ba38218143fab351fd5cc6d21ce54237ac6441da785d43c9',17),
4426:('1012444','81b8adfce29a7aebd7dfeadee0ee64dcd6b78430d29566b2c8c2e72b6ddc10c7',3),
4421:('1012582','f082c9cd9e3ce1e7e8f72015017f9484949a2eee205e86d61fcc9fe0eb78a81f',16),
4422:('1012471','f3e763d15eed86e9c2c8b36da9d593c2dda8c240486d222f669d8637d6343f0b',17),
4423:('1012522','09658e392d851f807236ac5076853b996a704f7f5f1a827efc6b272c5e501409',16),
4419:('1012469','99996f4728a8b7dc428617b56206daecc52f44ce910f88c57e7b7ac9c254cdb7',16),
4420:('1012481','ff9373fe5874d18d63b724222d57e10f602ada9441ffad2b3f2d23837be52f50',16),
4417:('1012558','9e7619b546a128dd8b138a5b37218591b59747035711c88054af1d86a7a2715e',16),
4418:('1012560','3c9d57d14d8dba65d751612ef22109d6c16ce56b72b68ebded3b53830f1a575f',16),
4415:('1012468','2020d4821c5ed6e0babd78be860d46e7a5006d8038f343e7fa3c2537d39b4535',15),
4416:('1012451','41d56968b31393f7e2e38a956ce84cc00f77008f34eb05e8252f4fda6cd62508',16),
4413:('1012527','4fcf3bfe2d3eb1d4f2c5ddfba889f007139626c39e875595f87ff97c62fb8956',16),
4414:('1012501','cb2353740f1c4a043ae0f1f95994ef514f54a5ca248f1cd5949aab3c0f01eadf',17),
4411:('1012482','6c8ba8a8de839dee29518754a8591163dc5a1460015a756bdb149d85905ae60a',15),
4412:('1012447','d9341096d3a5b4f71033e57c20d6e50a1541557417a17df1e351577cfe668a7d',16),
4409:('1012552','966e7dc9b72f5881cda74f8c525522d1e718b1d01a9e974be671a714e9b1ec48',15),
4410:('1012480','441b6addb3186c69f5b60fb257938e54d2926ef24776c298f366bf80772cf407',16),
4407:('1012487','305f5dd046007625f9dab9cf28e8c9ee1a949a9aee273a1602589e06c6ae9301',14),
4408:('1012446','0a284c6000b6a2910366831cdb7343fd40870d527432d1cf43200f3b13de057e',14),
4405:('1012574','5c90272848379ff530e6440b540c0932e63fe4f6d6355aac39c606bacffc68c4',12),
4406:('1012461','235c649c2975cd91b5b0051d88236c553afa4f2dd29a9299babcb8eac10ec4d6',14),
4403:('1012493','7bc6a690dbbfdfae3a6f4407a416cec6818f8398c8e2360d9ead4806f10bc65e',14),
4404:('1012483','1db34ab2a9311c6cb50ca7284027e47c0ce49550d48ed81d25b0da0106dc4255',16),
4401:('1012566','38ff74209ce602bc3b8989ba98a901768b15461c5ed18188682d09bf031c6f73',14),
4402:('1012503','98b30dd59b775a5d071afd5a6b6390576ba5c2542e987adc0f10ddab475d1b9f',13),
4398:('1012490','0f7c361bf3c9a6e38b358c17d91ac494a04a9f146af338eff9fcfa70113eb2a6',13),
4400:('1012539','44b70d0bd70a36072a2882df85ac9eb23fd3d7f7b90413f7db1d63cd29712125',14),
4396:('1012564','839e47bfd824df21d0d6c9bc0e63e979bab70a0b258f5627e19ab729fe71b055',13),
4397:('1012563','a06afe45367bb4695b63a1dfd9611087688829a04c227fa5924e3e5cf767c6fa',12),
4395:('1012502','a6b983dd4d8e61733e01909d116388e55af83c085a806f35f376f310d1413e4e',14),
4394:('1012562','5bce5c2e40f47d88344bd19f2384927cc18432e220d4085072ee493632f1ddae',14),
4392:('1012570','22962ed3664680863793774d08c2fb2443e2e03cbd7f9225df515deb6f56e3bf',5),
4393:('1012450','16cb1e413f76640c59df2e755b6f377009db0fe307da6f156e04e7b2241f52cc',15),
4374:('1012532','c4c207e1e7f6c5fcef6c8e9eb88a841ea9f7f0bdb642ab7d8f01b9ce1433d47b',16),
4375:('1012557','d4e359c80a2bc4bd16c70d26301b596943c60e29192955e8aca78271a816eda6',8),
4373:('1012508','98bd914cb189a4ad41d9b604b10b3c075d7986ddbb4ceac26a6e265deb87a6e3',17),
4371:('1012432','a20c6b41d0b6efe16a3d1d2c1030c3aa589cdc6eaf62a254d6fa045aac3ef950',8),
4372:('1012485','d0087c393cf6a48d1475215ecd35a69ee25b9d78a1a72d5bea5eb60530a47562',14),
}
IMAGES.update({4454: ('1012572', 'c8a948c2f7c647e6e09f46c0a4187afe4f5072fc8f572966ab62cf086e07dccf', 11), 4455: ('1012531', '15b575049168ee299ccffb878740333dc24dfaba8c0442b7963edc6400f15915', 17), 4456: ('1012578', '9cf8a9e1c6a3b8fd5e25d377f89e765b20eea47990a360f138f2c40c89b33f93', 8)})
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-953-birth-parallel:'+key))
# These original vernacular name forms are explicitly rendered differently in
# the matching parallel entry, with matching parents/date/house/sponsors.
# Preserve the copy's exact spelling as an observed alias of the original role;
# no global equivalence of similar given names or independent people is asserted.
REVIEWED_VARIANTS={
 (4422,'right row 1'):('father',),
 (4422,'right row 3'):('child',),
 (4422,'right row 4'):('child','father'),
 (4422,'right row 5'):('child','father'),
 (4422,'right row 6'):('child','father'),
 (4423,'left row 4'):('father',),
 (4423,'left row 5'):('father','mother'),
 (4423,'left row 6'):('father',),
 (4423,'left row 7'):('father',),
 (4423,'left row 8'):('child','father'),
 (4423,'right row 4'):('father',),
 (4423,'right row 5'):('child','father'),
 (4423,'right row 6'):('child','father'),
 (4423,'right row 7'):('child','father'),
}
def ingest(c,path,img):
    fid,sha,expected=IMAGES[img]
    late=img>=4392
    ref='TsDIAL 201/4a/953 — Voloshcha births 1821–1830 parallel register' if late else REF
    sid=uid('source:1821-1830' if late else 'source');pg=uid(f'page:{img}');url=URL+'#file-'+fid
    source_url=URL;source_title=TITLE
    if 4454<=img<=4456:
        ref='TsDIAL 201/4a/953 — Voloshcha births beginning 1803';source_title='Voloshcha Greek Catholic parish, natorum register beginning February 1803';sid=birth_uid('source:1803-register');pg=birth_uid(f'page:{img}')
    if img>=4460:
        source_url='https://archium.tsdial.archives.gov.ua/file-viewer/138213'
        source_title='Extractus ex libris metricalibus natorum parochiae rit. gr. Woloszczensis, 1831–1835'
        ref='TsDIAL 201/4a/954 — Voloshcha births 1831–1835 parallel register'
        sid=uid('source:954:1831-1835');url=source_url+'#file-'+fid
    if 4500<=img<=4504:
        source_title='Extractus ex libris metricalibus natorum pro parochia rit. gr. cath. Woloszczensi destinatorum, 1836'
        ref='TsDIAL 201/4a/954 — Voloshcha births 1836 parallel register'
        sid=uid('source:954:1836')
    if 4510<=img<=4513:
        source_title='Extractus ex libris metricalibus natorum pro parochia rit. gr. cath. Woloszczensi destinatorum, 1837'
        ref='TsDIAL 201/4a/954 — Voloshcha births 1837 parallel register'
        sid=uid('source:954:1837')
    if 4521<=img<=4524:
        source_title='Voloshcha parish parallel birth register, 1838'
        ref='TsDIAL 201/4a/954 — Voloshcha births 1838 parallel register'
        sid=uid('source:954:1838')
    if 4526<=img<=4530:
        source_title='Copia Metrices Natorum pagi Woloszcza cum Maynicz ex Anno 1839'
        ref='TsDIAL 201/4a/954 — Voloshcha births 1839 parallel register'
        sid=uid('source:954:1839')
    if 4536<=img<=4544:
        source_title='Copia Libri Metrices Natorum Parochiae gr. cath. Woloszczynensis Ecclesiae ad S. Joannem Baptistam, 1840'
        ref='TsDIAL 201/4a/954 — Voloshcha births 1840 parallel register'
        sid=uid('source:954:1840')
    if 4552<=img<=4565:
        source_title='Copia Libri Metrices Natorum Parochiae Woloszcza ex anno 1841 et 1842'
        ref='TsDIAL 201/4a/954 — Voloshcha births 1841–1842 parallel register'
        sid=uid('source:954:1841-1842')
    if img==4474:pg='4f705037-0382-5993-9dab-49ca53f76a40' # Seeded archival page UUID preserved.
    rs=list(csv.DictReader(path.open(),delimiter='\t'))
    assert len(rs)==expected and len({r['row'] for r in rs})==expected
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,source_title,source_url,None,'original','Latn','Link only; parallel register; independence not established.'))
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Image {img}',url,sha,'transcribed',expected,'Visually matched surviving parallel birth rows; no extra events or identities. Right page header reads 1822, conflicting with original and chronological sequence 1823; normalized dates use 1823.' if img==4404 else 'Visually matched surviving parallel birth rows; no extra events or identities.'))
    if img==4454:c.execute("UPDATE page SET expected_rows=17,notes=? WHERE id=?",('Six newly recovered births and eleven matching parallel entries; all 17 visible rows preserved.',pg))
    if img==4404:c.execute('UPDATE page SET expected_rows=? WHERE id=?',(expected,pg))
    if img==4474:c.execute("UPDATE page SET source_id=?,status='transcribed',expected_rows=?,notes=? WHERE id=?",(sid,expected,'Full archival page indexed; previous selected Maria Pinczak transcription upgraded to original museum row and parallel citation.',pg))
    if img==4472:c.execute("UPDATE page SET expected_rows=15,notes=? WHERE id=?",('Mixed evidence: 14 sole surviving archive births in missing July–October 1834 leaves; 1 linked November original.',pg))
    if img in (4541,4542):
        c.execute("UPDATE page SET expected_rows=?,notes=? WHERE id=?",(9 if img==4541 else 8,'Mixed evidence: one of six missing original November 1840 births indexed directly from this page; eight matched comparisons.' if img==4541 else 'Mixed evidence: five missing original November 1840 births indexed directly from this page; three matched December comparisons.',pg))
    if img==4562:c.execute("UPDATE page SET expected_rows=6,notes=? WHERE id=?",('Mixed evidence: three March births matched to final original volume IV entries; three later births indexed directly.',pg))
    for r in rs:
        rid=uid(f'{img}:{r["row"]}')
        keys=('birth_literal','baptism_literal','house','child','sex','religion','legitimacy','father','mother','parents_condition','sponsor_1','sponsor_2','sponsor_condition','locality_literal')
        keys+=tuple(k for k in ('midwife','midwife_role_evidence','baptizing_priest','midwife_approval_as_written') if r.get(k))
        tr=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in keys)
        conf='qualified' if r['notes'] or '[' in tr.replace('[blank]','') else 'clear'
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'birth_parallel',tr,'Latn',conf,r['notes']))
        for k in keys:
            norm=r['birth_normalized'] if k=='birth_literal' else r['baptism_normalized'] if k=='baptism_literal' else None
            v=r[k];c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,norm or None,'blank' if not v else 'qualified' if '[' in v else 'clear',None))
        if not r['original_page']:
            # A parallel record may not resolve to exactly one original, e.g. twins.
            # Keep the source record discoverable and both candidate citations without
            # joining either childhood event or adding a new person/event.
            assert r['notes']
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'comparison_status','Unresolved parallel record',None,'uncertain',r['notes']))
            if img==4373 and r['row']=='right row 9':
                for candidate_row in ('right row 2','right row 3'):
                    candidate=birth_uid(f'museum-2-22:12:{candidate_row}')
                    assert c.execute('SELECT id FROM record WHERE id=?',(candidate,)).fetchone()
                    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'candidate_'+candidate_row.replace(' ','_'),f'Voloshcha school museum 2-22; PDF page 12; {candidate_row}','https://kamenyar.info/wp-content/uploads/2025/01/2-22-stysneno.pdf#page=12','uncertain','Possible twin attribution; no event or identity equivalence asserted.'))
            continue
        volume='2-22' if 4454<=img<=4456 else '2-24' if img>4471 or (img==4471 and r['row'].startswith('right')) else '2-23' if img>=4394 else '2-22'
        oid=museum_birth_record_id(volume,r["original_page"],r["original_row"])
        rec=c.execute("SELECT r.id FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id WHERE r.id=? AND s.archive_ref=?",(oid,f'Voloshcha school museum {volume}')).fetchone()
        assert rec,(r,oid)
        e=c.execute("SELECT date_normalized,house_number_original FROM event WHERE source_record_id=? AND event_type='birth'",(oid,)).fetchone()
        assert e
        if (r['birth_normalized'] and r['birth_normalized']!=e[0]) or r['house']!=(e[1] or ''):assert r['notes'],('Conflicting date/house must be noted',r,e)
        c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,oid,'parallel_register_entry',r['notes']))
        k='comparison_copy_'+str(img)+'_'+r['row'].replace(' ','_')
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(oid,k,f'{ref}; Image {img}; {r["row"]}',url,'qualified','Parallel register entry; '+tr+' | '+r['notes']))
        # The original 1829 Anna Misiak row gives the month with no legible
        # birth day; matching copy independently supplies the exact date.
        if img==4422 and r['row']=='left row 9':
            day=r['birth_normalized']
            assert day and day.startswith('1829-06-') and e[0] in ('1829-06',day)
            c.execute("UPDATE event SET date_normalized=?,date_original=?,date_precision='day',calendar='Gregorian (assumed)' WHERE source_record_id=? AND event_type='birth'",(day,r['birth_literal'],oid))
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(oid,'birth_date_parallel',r['birth_literal'],day,'clear',f'Original birth day not legible; exact date from parallel register {ref}, Image {img}, {r["row"]}. {url}'))
        if img==4502 and r['row']=='right row 15':
            day=r['birth_normalized']
            assert day=='1836-09-17' and e[0] in ('1836-09',day)
            for kind in ('birth','baptism'):
                existing=c.execute("SELECT date_normalized FROM event WHERE source_record_id=? AND event_type=?",(oid,kind)).fetchone()
                assert existing and existing[0] in (None,'1836-09',day)
                c.execute("UPDATE event SET date_normalized=?,date_original=?,date_precision='day',calendar='Gregorian (assumed)' WHERE source_record_id=? AND event_type=?",(day,r[kind+'_literal'],oid,kind))
                c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(oid,kind+'_date_parallel',r[kind+'_literal'],day,'clear',f'Original exact day illegible; recovered from matching parallel register {ref}, Image {img}, {r["row"]}. {url}'))
            continue
        for role in REVIEWED_VARIANTS.get((img,r['row']), ()):
            obs=c.execute("SELECT id,person_id,name_as_written FROM observation WHERE source_record_id=? AND role=?",(oid,role)).fetchall()
            if len(obs)!=1 or not r.get(role):continue
            oid_ob,person,raw=obs[0]
            alt=r[role].strip()
            if alt.casefold()==raw.casefold():continue
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(rid+':reviewed-variant:'+role),person,oid_ob,alt,'Latn',None,'other_alias','observed',f'Parallel register name as written; {ref}; Image {img}; {r["row"]}; {url}'))
        if r['baptism_normalized']:
            date=r['baptism_normalized'];p=precision(date)
            prior=c.execute("SELECT date_normalized FROM event WHERE source_record_id=? AND event_type='baptism'",(oid,)).fetchone()
            assert prior
            # A contradictory parallel date is a source observation, not permission to overwrite
            # the original. Require an explicit discrepancy note and retain both record fields.
            if prior[0] is not None and prior[0]!=date:
                assert r['notes'] and 'conflict' in r['notes'].lower(),('Unexplained parallel baptism conflict',r,prior)
                c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(oid,'baptism_date_parallel_conflict',r['baptism_literal'],date,'uncertain',f'Original baptism date {prior[0]}; parallel register {ref}, Image {img}, {r["row"]}, differs. {url}'))
                continue
            if date<e[0]:
                assert r['notes'] and 'conflict' in r['notes'].lower(),('Unexplained baptism before original birth',r,e)
                c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(oid,'baptism_date_parallel_conflict',r['baptism_literal'],date,'uncertain',f'Parallel date precedes original birth {e[0]}; no baptism date inferred. {url}'))
                continue
            original=c.execute("SELECT value_as_written FROM record_field WHERE record_id=? AND field_key='baptism_literal'",(oid,)).fetchone()
            original_has_date=original and original[0] is not None
            c.execute("UPDATE event SET date_normalized=?,date_original=?,date_precision=?,calendar='Gregorian (assumed)' WHERE source_record_id=? AND event_type='baptism'",(date,r['baptism_literal'],p,oid))
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(oid,'baptism_date_parallel',r['baptism_literal'],date,'clear',f'Date is confirmed by parallel register {ref}, Image {img}, {r["row"]}; museum record also includes baptism date. {url}' if original_has_date else f'Date is from parallel register {ref}, Image {img}, {r["row"]}; museum record lacks an explicit baptism date. {url}'))
    assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==expected+{4454:6,4472:14,4541:1,4542:5,4562:3}.get(img,0)
    return expected
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        for img in sorted(IMAGES):print(img,ingest(c,BASE/'comparisons'/f'tsdial-201-4a-{954 if img>=4460 else 953}-births-img{img}.tsv',img))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4376'),uid('source'),'Image 4376',URL+'#file-1012486','b5f91d196d173b224535f6c84bcffcedad03893ccd00bb45cd7b72cde5943680','non_record',0,'Refilmed duplicate of image 4375, same birth rows and facing marriage title; not indexed again.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4391'),uid('source:1821-1830'),'Image 4391',URL+'#file-1012442','ed982bd65bdc68b53457ec24de51fb1814070003bebff1a81c05b9559424cf24','non_record',0,'Intentionally refilmed duplicate of final 1820 death page and facing title for 1821–1830 birth copies; no duplicate rows.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4399'),uid('source:1821-1830'),'Image 4399',URL+'#file-1012448','8ab2549e0cb161fdbc43856878a09dacbdb6574b162a7156f5190d1b5dd56e7f','non_record',0,'Refilmed duplicate of image4398 physical pages12–13; no duplicate entries.'))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Final 1830 entries, closing baptism/confirmation certification by Michael Janowski and comparison signature Simeon Frankowicz, Bykower Capellan; facing page blank. Full two-page image retained as citation.',uid('page:4426')))
        for im,fid,sha,note in [(4457,'1011714','c61b099af7cbade8283c198a572cd231ac6ce0d2964017249f008f30a7c45b4d','Microfilm cover and condition notices; no genealogical entries.'),(4458,'1011724','9645f12310d043ec11c6925268ec17288e7cf5b6afb0cc8dd42c9e2cf7f81b40','Archive certification sheet; no genealogical entries.'),(4459,'1011661','a2c939a7f47f8c704db5231d3d8636f7d9bafe1a6cbef1a331153be68f236829','Title Extractus ex Libris Metricalibus Natorum Parochiae rit. gr. Woloszczensis, 1831–1835; no births.')]:
            c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid(f'page:{im}'),uid('source:954:1831-1835'),f'Image {im}','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-'+fid,sha,'non_record',0,note))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Left page blank; right starts 1831 extracts.',uid('page:4460')))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Transcribed both sides; final crossed-out June 29 row is not a second entry; continuation on next page.',uid('page:4463')))
        c.execute("UPDATE source SET edition_kind='certified_copy',rights_note=? WHERE id=?",('Link only; archival extract certified de verbo ad verbum by parish priest Michael Janowski 31 December 1835 (image4477), with seal. Observed omissions and disagreements mean original records control where available.',uid('source:954:1831-1835')))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Final six birth rows and signed/sealed certification, 31 December 1835, that extract agrees word for word with original; observed omissions/discrepancies documented separately.',uid('page:4477')))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Left March1835; right heading April but six entries are August in original; original April–July folio entirely absent from this extract. Exact matching entries compared; original-only births retained.',uid('page:4475')))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4500'),uid('source:954:1836'),'Image 4500','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011772','b0c0be7af56feb904b459ab327e5948477c8a019735d3271f87596bd9f88f2f1','non_record',0,'Right title of distinct 1836 birth extract; left blank.'))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Left blank; right 13 births January–February 1836; collective parish heading names Voloshcha, Lady and Mainych, not individual locality.',uid('page:4501')))
        c.execute("UPDATE source SET edition_kind='certified_copy',rights_note=? WHERE id=?",('Link only; 1836 extract certified word for word by Michael Janowski, 5 January 1837, with signature and parish seal, image4503. Source discrepancies retained.',uid('source:954:1836')))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Final ten 1836 birth rows, signed and sealed certification January 5 1837; facing title of 1836 marriage extract.',uid('page:4503')))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4504'),uid('source:954:1836'),'Image 4504','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011719','05ede67250217460b3f569b847448f6a921b696cba3b70b9c0f2cbf109d81e48','non_record',0,'Intentionally refilmed duplicate of image4503, including facing marriage title. No duplicate rows.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4510'),uid('source:954:1837'),'Image 4510','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011671','d000603ddb66ca2fe4390ecaa05450abf6b0a39694f45540611858e970e8a2f1','non_record',0,'Right title of 1837 birth extract; no birth entries.'))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Left blank; right eleven January 1837 birth rows; collective parish heading Woloszcza, Mainicz and Lady.',uid('page:4511')))
        c.execute("UPDATE source SET edition_kind='certified_copy',rights_note=? WHERE id=?",('Link only; 1837 word-for-word extract certified 15 February 1838 with signature and seal, image4513. Some names/house numbers and dates differ; exact source differences retained.',uid('source:954:1837')))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Ten valid birth rows on left, one on right followed by signed/sealed certification dated15 February 1838. Left physical row4 struck out as duplicate of Feodorus recorded February25; not counted as new birth.',uid('page:4513')))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Left prior year death certification; right nine first 1838 birth rows. Faded handwriting; comparison to original retains discrepancies.',uid('page:4521')))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Final ten 1838 birth rows; signed baptism/confirmation certification by Michael Janowski. Original register contains additional omitted births and differing fields.',uid('page:4524')))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4525'),uid('source:954:1839'),'Image 4525','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011761','6b484df1e5643471fbcede1f0b27d0485afbeaed8f24579020dadfb6cdffa14b','non_record',0,'Title slip of 1839 copy; left blank.'))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Left covered by reverse of title slip; right first surviving five birth rows Jan30–Mar3. Earlier January original births not in visible copy.',uid('page:4526')))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Eight left entries and five valid right entries (physical rows4–8); three crossed wrong-year rows at right top excluded, no extra events.',uid('page:4529')))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Six final 1839 births, closing comparison signature dated May1840, right title of 1839 marriage extract.',uid('page:4530')))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4535'),uid('source:954:1840'),'Image 4535','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011735','9dcddfc8473c5f8ffd7ed241e487b53d2d5ef8c0642bba877276edfe693d39ce','non_record',0,'Title of 1840 parallel birth register; left blank.'))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Title repeated on left; two birth entries on right.',uid('page:4536')))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4550'),uid('source:954:1841-1842'),'Image 4550','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011728','d5bb1118ae338d5bd8c0ee33599150d2bcc1c4d84422edb411eb6688dec00275','non_record',0,'Right title of 1841–1842 birth copy; left last 1840 deaths, to be indexed separately in death series.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4551'),uid('source:954:1841-1842'),'Image 4551','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011731','e565f5567f87ae3b54b0d070cdf9ae3645b6f8a3d03bf3f93e8d150052f11b0d','non_record',0,'Intentionally refilmed duplicate of 4550, including right 1841–1842 birth title.'))
        c.execute("UPDATE page SET notes=? WHERE id=?",('Left blank; three January1841 birth entries right.',uid('page:4552')))

        c.execute("UPDATE page SET notes=? WHERE id=?",('Last two 1840 birth entries and signed examination against original; right 1840 marriage title.',uid('page:4543')))
        c.execute("UPDATE source SET edition_kind='certified_copy',rights_note=? WHERE id=?",('Link only; signed examination against the original register on image4543. Six November births absent in the surviving original; discrepancies retained.',uid('source:954:1840')))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4544'),uid('source:954:1840'),'Image 4544','https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011751','ee9c816a3f1b64978412e4f0fa36c282f0e93052776c16f5387f4caaac62098e','non_record',0,'Intentionally refilmed duplicate of 4543, explicitly labeled; no duplicate entries.'))
        c.execute("UPDATE source SET edition_kind='certified_copy',rights_note=? WHERE id=?",('Link only; closing comparison signature May1840 image4530. Omissions and comparative discrepancies preserved; original controls where available.',uid('source:954:1839')))
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
