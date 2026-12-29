"""Marriage-banns observations, distinct from completed marriages."""
import csv,sqlite3,uuid,re
from pathlib import Path
from ingest_births import person_name,surname_token,precision
BASE=Path(__file__).parent
REF='Voloshcha museum 2-20'
URL='https://kamenyar.info/wp-content/uploads/2025/01/2-20-stysneno.pdf'
SHA='4a0b7a5c900ec98ea749566fd7f3e33a21d9b3f00e6dc0968663b25e6ed04036'
PAGES={83: ("ff5822159407939d225a9d16ac186aa98a3797e32c07514014a0244dd17a6eb4",10),84: ("be202677d74db961fb6780139a9f0cf30bd3b0bbf0616ed5ffac51650c3a389f",2),81: ("173db3a6c36c58bad62dd593837079127251bf08cd69627a1a3ebcec2d686448",8),82: ("e5bf6541c61f537371c717211700f83b8fc310af6f784f55df7f6ee8284dbafa",9),79: ("1e2f31de0626e20bb5340c42d3a2cbbee09dccd6d55b930190fe52fe8d642791",10),80: ("27e4bf906b94b05dd240169e0017c2be191904d1b596527525b1bbbd5a51a9d5",10),77: ("d7e04a78a44bfca8df4b4fc8a6f8f78924bdf66b1ab8a77caee1c4f8bb99d615",10),78: ("60ac72210a041f731e9ff1bb221f68126a40ae7e3e4bfeab29a5a0d57c6617c6",10),75: ("3ae178e65f4818d6ce84f2ac95da903d5e8e5d0c9590d0aad3c1160867905dd4",9),76: ("499168202a3ad469f7794e7d42f55b2eb17186c8277cbad9719211f367fd10dd",9),73: ("843224d2ac4c4e267d67efcb8501f5e528a7ecfb1b0c9bfc948a004a6dfa2496",12),74: ("4175e49c42c0f714e7ab8e44c4b95804506bedd8663bc8a932239755f50de9b2",10),71: ("07ade30b4b6469486b1ebdaf33a285feccedcc57cc7978539cdf46dfb5d321ce",8),72: ("f138b6c349b58b3c31460e05996f473edb1a8ac1f4e659f7dd57dd0bb0518a07",10),69: ("87634d27b2bda3b550296ad89cb7dc76a70ab8ea98d4d6b59855634901547eb6",9),70: ("17d14f0374395bc87d6ca489a8c44da3ab61e41b061366a827aa1cb1a269c6bd",8),67: ("1fba29de87a0c50862b0394296c13910591f1dfe6c873bc4ae5a0d5f8fc24443",8),68: ("d1d46593c109a9ad44c15f63411440e15c75f8f4dc74202565cb852a8437dfa2",10),65: ("e835126d9c183b56538b3dc2c371eb0c18bedbfa5c2bfcf05b0383840af5e4c5",11),66: ("418a28a9faae3927b627e79fa82461b9ccb4bee7957e79a25471b775e2d7eb75",9),63: ("bcb40151e7fd368e9e191cda7977a50db3ca88f47818424d92bfa4e4a130f70a",10),64: ("ba252367cd7238402a662467f4fdd2600b90dfd6a6c5ab4cffe304fd5f9fed3e",13),61: ("ef180607fed2baf48c921c98aead2640a41be9cbf8560194bdbaf5e066829adf",11),62: ("91d7557ab8beae7eb50aca3ac9777351d8c303afad468a69536017384108d814",12),59: ("ee615ef61571fdb9b4f64dddd27c6f9fdbeb6e1d849510e864b45583c9102bad",13),60: ("237c91777efeabcce34730f68a3df9c72d91dbe5c734dfb590ccd3019a0769ee",11),57: ("5c023f5e55ae6c710ae97a49e452cd257bde59f768e7528e613934d6160a4fa0",12),58: ("83dc7839888d55168e65a8200ceb32195c3cd8b66cdd2e9d936337773d036368",12),55: ("5711a4f09da448a5906b9664d0c294690a8a6389c6e534466a760358f9849142",14),56: ("9f3516323b047bd9eaa391cfa34f8ef9fb58ae93f3a8278aaf018a3acbbe55a9",13),53: ("f8ccd8eb7bb5fa1ec704b1c297efcc2088fa86a4b7bf89150d036774f5305dbb",5),54: ("a2108526e2da0d876f412907e1374d9a56170212bb22b6ab5b8b199706da8eae",14),50: ("4d8309ed19729a2f8f87b6196379dbb8ce3b43cc2baefba3b26d60a407c960d2",9),51: ("2aa79091aea1d9684b491c2ba42c3a661e300ac46557058447f143a0e65bb0f9",7),52: ("25508e5be597259fe6048c2d78b4dfb69c66da432d324a802193758f2bbeec93",8),47: ("f44fa3e808a50371dc16836d7f0637765289323c676f6e54e826def1bdb7d529",8),48: ("916f0549e184070e2d809a11f24824f2c7df453713241c7cb47d4315897b565f",6),49: ("ef395f1ff1ced2f8f6647b382a5488ca87f2b611015d2448f5c15b8602b3e72b",8),44: ("f3ef150a99b148a6d39e96105a9209514de8713987e84a9e42ca9782c5c56c15",8),45: ("5dc5cbe61d558e88ee851a93d62543a4aaa0b84c68a16a5fd67fddd1fb45670a",7),46: ("a98006eeedaa2e29ab8f0f3903547e96209a27165054dabe0f68a2f06f1ca5f8",7),41: ("4839ad6f62d32dc078632d70dad3485cd85397d28ae45af31924ea4af8c96df1",6),42: ("8b09d64e2594b4b5941050b4df0cc62a09d1217b0fdb9bca936b8550cc300f36",6),43: ("778f56ac99e9b57f1cf29d75b28d1403567b8797b5ca516def31a5deaa211efd",7),38: ("143ececf514c1a4ff10a94e3b3f21a21d19f165a8f25649438fb1bc868719bb6",8),39: ("a083cdae7786c3beee54f64f19ffee8d4041953366ccf609641b149050ad6ea1",6),40: ("29a5c5ac55980c455fb633073f6b31fa0104fc4623ffdee2d53d805ff07a8920",6),35: ("2a643c07132fad3ed8717175440d9babc67d296afd3969dfd909c9ef33af0ede",8),36: ("4f6d4c367d7ff41d240c3e4ac3941ec555a45936021d63d0405cc6489bb49c6e",8),37: ("5ce278d53b3b8b5c1e2736f3c1e7711b3729013a3de1096fe45659eec59aa3ec",7),32: ("af95588953675865d8896c4dd976cf8c2180fe87a03a3fd2d2909267bf7d5e02",3),33: ("acaa947ed2b1a624f3f79c4945a31400048cea2ff79e31acb2323fa0edf1e3e9",7),34: ("c255f2e0d5c4f3f31050a505b14f8416ab0ea56645ecf9b10956725ee9ce9a2b",9),29: ("644f6bd4196de7683eaf1ae2afe75ff680730bbd7312ca887e6684cf192a9571",9),30: ("bb4e98f90e896b90829c530186f72414e13e0641655eff731860bc208fbf3056",8),31: ("96702ffe769223f539cb4b87b2c57cc242458354003cd307ff05ced18c434e71",4),26: ('54831f517bda01587a410e8e37fcfa573ffc80d723d08a4f72775ab4952999ad', 8), 27: ('73135e6808077825d5c389b3b68e95531b558ce3239a5c65ea426b528a0a8528', 8), 28: ('c7b253a1c525240dc8f67cca5e8ea0bc2d972d60c670901ddca7d25de9617b1c', 9),23: ('e57df9e3bc3ba5f7c63333186397dce370d3976427e533c88841797583d6419f', 11), 24: ('51a3e44c32989ecab9e13e5b8b0d0e24cd5bd2565517e53dfa3bc2c4c0592cc6', 9), 25: ('3b50c0f6252513ef400eede92c3864d9de2506b44417e0f83a6c26cb50f43d08', 11),20: ('c6f76a2859eaed81293043dca8f7c21ad8ccf8cc491043e6b1dfc0bf6fa85eed', 9), 21: ('44a9cea51ee386cc2a785fa66d392cc5df3268a644769fc460a83c516619d7f7', 8), 22: ('fb1ecfd068ee1b2831ef15052288c0b8bae073bbdfe7a5649a5bbeac08301718', 9),17: ('a847d3185c97c91f4f03bb35a854d8a8597fab4070a9ab4add56ea2a567e3fbc', 7), 18: ('1b1ed2fa677ed1e1f6fda043d1c978134e96ff6946b03e6bc1cb82cb77ed9ab1', 7), 19: ('d81f7a3677dfaf2f3d7f67d87025b2775dd48a17f01116b26892e2912fe685b6', 9),14: ('b0b1b0224591d3c88dff227fe85bb1296ee3b255b2f683d8a09748ada0c4b635', 10), 15: ('83de85c20e89abad58d75bbdfd6cf2121a3b67701e16419e4312df1f1dce9ff3', 9), 16: ('067ca9e0fba4745f6304b86d7ed8a008037ad6550f5e53c17a4b4a8fb2fd64d3', 8),11:("845cfb7e51fa41a99ce42798a175f4e26a71d0395657e84df5579b55da9a1004",8),12:("b914b82e86d69ffbcd56ba121af92fe32cbac28eb33c080541030e13d2c6ebb8",8),13:("238a4b83e0fe78efb207193571fe19534392a4bfa685b9f09dd492d72a4bf330",10),8:("e66ca2e5237cef475dcb4da724587828398b6909fa81670f26d6137146873ee7",7),9:("973a033ecf5d06398572fb8472f7ee997fb291c6ec3ec904bde06e045b334722",8),10:("c77b5d80169892cbfeadf33706e53f39891f4eea08b7eba427a83dbeb418e3d2",8),5:("b6e60fbc54cdc4a024bf12c1323052949424da0698b7f01358c6928af7d24b57",6),6:("76d0629253e95595012217b841099d28a755774db3c149b84093312a5badc5ce",8),7:("521b8b549a7c8ff32a2fb01444f1869b138ee7a33a80b96ccc775bbf540a5c79",7),3:('375bd804ee5af94965c25186c29851b4a007ee41271d620c14c8a9c8e75a01c6',8),4:('0f531804f4195eaa19fb4cb4b933ebf43f5258c62c6d618c6d5752f0929f22ea',8)}
# Later banns sometimes name maternal parents without repeating the role label.
# Manually verified source phrases only, keyed to the exact row. Keep full literal.
EXPLICIT_MATERNAL_PARENTS={
 (67,'left row 2','bride'):('Івана Ма[неясно]',None),
 (65,'right row 2','bride'):('Івана Чайки',None),
 (65,'right row 4','groom'):('Захарка Тершака',None),
 (65,'right row 4','bride'):('Романа Кусписа',None),
 (65,'right row 5','groom'):('Яця Нечипора',None),
 (66,'left row 1','bride'):('Миколы Удіака',None),
 (66,'left row 2','groom'):('Захарка Тершака',None),
 (66,'left row 2','bride'):('Яця Бокала',None),
 (66,'left row 4','bride'):('Михаила Чайки',None),
 (66,'left row 5','bride'):('Олексы Нечипора',None),
 (66,'right row 1','groom'):('Гриня Собка',None),
 (66,'right row 1','bride'):('Івася Нечипора',None),
 (63,'left row 4','groom'):('Івася Грущака [?]',None),
 (63,'left row 4','bride'):('Юра Войка [?]',None),
 (63,'right row 1','bride'):('Олексы Нечипора [?]',None),
 (64,'left row 6','bride'):('Івася Грущака',None),
 (64,'right row 6','bride'):('Марка Грыника',None),
 (61,'left row 1','groom'):('Яцка Дудича','Євы зъ Крупачовыхъ'),
 (61,'left row 2','bride'):('Михаила Витрикуша',None),
 (61,'right row 3','groom'):('Михаила Нечипора',None),
 (61,'right row 3','bride'):('Василя Крупача',None),
 (61,'right row 4','groom'):('Кузьми Гвоздяка',None),
 (61,'right row 4','bride'):('Микиты [?] Удіака',None),
 (61,'right row 5','groom'):(None,'Февроніи Шиха'),
 (61,'right row 5','bride'):('Андруха Гвоздяка',None),
 (61,'right row 6','groom'):('Олексы Нечипора',None),
 (61,'right row 6','bride'):('Олексы Гвоздяка [?]',None),
 (62,'left row 1','groom'):('Мацька Возняка',None),
 (62,'left row 3','bride'):('Федя Сѣха',None),
 (62,'left row 4','groom'):('Микиты Костирки',None),
 (62,'left row 4','bride'):('Михаила Витрикуша',None),
 (62,'right row 1','groom'):('Гриця Нечипора',None),
 (62,'right row 3','groom'):('Федька Тершака',None),
 (62,'right row 3','bride'):('Андруха Войтова',None),
 (62,'right row 5','groom'):('Івана Нечипора',None),
 (62,'right row 5','bride'):('Антона Стебельского',None),

 (59,'left row 3','groom'):('Iwana','Paraski Maslyów [?]'),
 (59,'left row 4','bride'):('Jaska Dudycza','Jewki z Krupaczowych'),
 (59,'left row 6','groom'):('Ostaśka Dudycza','Jewy z Terszakowickich [?]'),
 (59,'right row 4','groom'):('Iwasia Sedejki',None),
 (59,'right row 6','groom'):('Mykoły','Marusi Zwaryczowych'),
 (59,'right row 6','bride'):('Stefana','Pazi Stebelskich'),
 (60,'left row 1','bride'):('Wasyla Bokaty',None),
 (60,'left row 2','groom'):('Pawła Badeckiego','Marty z Steciszkowych [?]'),
 (60,'left row 2','bride'):('Petra Halaka','Kaski z Melkowych [?] z Maynicza'),
 (60,'left row 3','groom'):('Iwanka Hruszczaka',None),
 (60,'left row 3','bride'):('Iwaka Kalamona','Mary z Jachnowych z Hruszowy'),
 (60,'left row 4','groom'):('Ławryka Badeckiego','Kaski z Humnickich [?]'),
 (60,'left row 5','groom'):('Fedka Terszaka','Anny z Woytowiczów'),
 (60,'left row 5','bride'):('Pawła Stebelskiego','Maryśki z Gwozdiaków'),
 (60,'left row 6','bride'):('Mychajła','Halki Gwozdiaków'),
 (60,'right row 3','bride'):('Якима Нечипора','Марiи зъ [неясно]'),

 (57,'left row 1','bride'):('Hrynia Terszaka','Kaski z Iwanczowych z Hruszowy'),
 (57,'left row 5','bride'):('Iwasia Stebelskiego','Kaski z Tymkonowych [?] z Tatar'),
 (57,'right row 3','groom'):('Fedka Terszaka','Anny z Woytowiczów z Mostów'),
 (58,'left row 2','groom'):('Mykoły Udiak','Magdy z Halaków'),
 (58,'left row 4','groom'):('Hrynia Necypora',None),
 (58,'left row 4','bride'):('Iwanka Krupickiego [?]','Jewki z Lewyków'),
 (58,'right row 2','bride'):('Andrucha Steczyszynnego',None),
 (58,'right row 4','groom'):('Iwania Zyda',None),
 (58,'right row 5','groom'):('Mychajła Hruszczaka',None),
}
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-museum-2-20:'+key))

def source(c):
 sid=uid('source')
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Protokol Zapowiedzi Tomus I — Greek Catholic marriage banns, Voloshcha, 1816–1866',URL,SHA,'original','Latn','Historical transcription and source links only; original scans remain at holding institution.'))
 for i,sha,note in [(1,'cbcbec88a07a7299933d1d227999553e5301f07c061cd2ddf2e6dcee2a6b05ef','Cover labelled Protokol Zapowiedzi Tomus I.'),(2,'df63fd86d2ecbcce74031b000d7a4426f7183ba2b68600fd9bb69b3cce867cc1','Inside title page: Protocol of banns of the Greek Catholic parish of Woloszcza, begun 1816.')]:
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid(f'page:{i}'),sid,f'PDF page {i}',URL+f'#page={i}',sha,'non_record',0,note))
 c.execute("UPDATE source SET source_script='Latn; Cyrl' WHERE id=?",(sid,))
 return sid

def ingest(c,path,img):
 sid=source(c);sha,expected=PAGES[img];pg=uid(f'page:{img}')
 rows=list(csv.DictReader(path.open(),delimiter='\t'))
 assert len(rows)==expected and len({r['row'] for r in rows})==expected
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'PDF page {img}',URL+f'#page={img}',sha,'transcribed',expected,'Visible rows on current leaf indexed; background fragments belong to subsequent leaves. Qualified readings retained.'))
 for r in rows:
  rid=uid(f'{img}:{r["row"]}');eid=uid(rid+':banns')
  script=r.get('source_script') or 'Latn'
  assert script in ('Latn','Cyrl')
  language='pl' if script=='Latn' else None
  fields=[k for k in r if k not in ('source_script','groom_latin_alias','bride_latin_alias','calendar_basis','page','row','groom_name','bride_name','first_normalized','notes','wedding_date','wedding_place')]
  transcript=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in fields)
  conf='qualified' if r['notes'] or '[' in transcript.replace('[blank]','') else 'clear'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'marriage_banns',transcript,script,conf,r['notes'] or None))
  date=r['first_normalized']
  house_numbers=list(dict.fromkeys(r.get(role+'_house','').strip() for role in ('groom','bride') if r.get(role+'_house','').strip().isdigit()))
  house_literal='; '.join(house_numbers) or None
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'marriage_banns',r['banns_1'],date,precision(date),r.get('calendar_basis') or 'Gregorian (assumed)','Woloszcza parish banns register','Voloshcha parish (individual village not established)',house_literal,rid))
  for k in fields:
   v=r[k];normalized=date if k=='banns_1' else None
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,normalized,'blank' if not v else 'qualified' if '[' in v or (k=='banns_1' and r['year_literal']=='[damaged]') else 'clear',None))
  if r['annotation'].split(';',1)[0].strip().casefold() in ('copulati','copulavit','w kościele był ślub benedykowany','ślub był benedykowany w kościele','ślub był benedykowany w manastyr[cu]','w kościele był ślub benedyko[w]any','ślub był w kościele benedyko[w]any','ślub w kościele był błogosławiony','ślub błogosławiony w łacińskim kościele w wołoszczy','ślub błogosławiony na terszakowie','ślub błogosławiony w dorozowie','ślub błogosławiony w łacińskim kościele','ślub błogosławiony na tynowie 850','ślub błogosławiony w łące w r.1850','ślub błogosławiony w hruszowie w r.850','ślub błogosławiony na tynowie 1851','ślub błogosławiony w łacińskim kościele 851'):
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'reported_wedding_outcome',r['annotation'],'married_date_not_stated','clear','Marriage marked completed; date not stated. Do not equate banns date with wedding.'))
  if r['wedding_date']:
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'reported_wedding_date',r['annotation'],r['wedding_date'],'qualified' if '[' in r['annotation'] or r['year_literal']=='[damaged]' else 'clear','Recorded wedding outcome, not a duplicate wedding event.'))
  if r['wedding_place']:
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'reported_wedding_place',r['annotation'],r['wedding_place'],'qualified' if '[' in r['wedding_place'] else 'clear','Place noted in outcome column; not independently established.'))
  original={}
  def add(role,key,raw,name,notes=None):
   if not raw:return None
   pid=uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
   c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-29T00:00:00Z','provisional'))
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,script,r.get(key+'_age') or None,notes))
   actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
   original[actual]=pid
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'as_written'),actual,oid,raw,script,language,'as_written','observed',None))
   # Direct-name extraction distinguishes own name from parent/spouse references.
   # An uncertain reading is retained as literally transcribed, not normalized blindly.
   if name and '[' not in name:
    if name!=raw:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'other_alias'),actual,oid,name,script,language,'other_alias','observed','Own-name portion of recorded phrase; maiden status not inferred.'))
    normal=person_name(name,surname_token(name)) if script=='Latn' else None
    if normal:
     for val,alias_script,kind in [(normal[0],'Cyrl','canonical_ukrainian'),(normal[1],'Latn','latin_alias')]:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+kind),actual,oid,val,alias_script,'uk',kind,'proposed','Proposed name normalization, original wording retained.'))
   if script=='Cyrl' and key in ('groom','bride'):
    alias=r.get(key+'_latin_alias','')
    if alias:
     assert '[' not in name and '[' not in alias
     c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'transliteration'),actual,oid,alias,'Latn','uk','latin_alias','proposed','Proposed transliteration of confidently read Cyrillic name; historical original retained.'))
   return actual
  def rel(a,pred,b,note):
   if a and b and a!=b:
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+pred+':'+original[a]+':'+original[b]),a,pred,b,eid,rid,'observed',note))
  for role in ('groom','bride'):
   spouse=add('prospective_'+role,role,r[role],r[role+'_name'],'Named prospective spouse in banns; no marriage inferred.')
   for kind,pred in [('father','father_of'),('mother','mother_of'),('prior_spouse','former_spouse_of')]:
    raw=r[role+'_'+kind]
    if not raw:continue
    if img>=61 and raw.startswith('[имя неясно]'):continue
    # Unclear named references remain attached but relationship is only the role as written.
    # Richer later banns distinguish the mother's own name from her parents.
    # Keep the full literal source phrase and extract only explicitly stated names.
    own=raw
    if kind=='mother' and img>=53:
     own=re.split(r'\s+(?:urodz(?:onej|\.)?|zrodzonej)?\s*z\s+ojca\b',raw,maxsplit=1,flags=re.I)[0].strip()
     if img>=57:own=re.split(r'\s+(?:urodzonej|zrodzonej|urodz\.)\s+z\s+',own,maxsplit=1,flags=re.I)[0].strip()
     if img>=59:
      own=re.split(r'\s+(?:z\s+(?:rodziców|\[ojca\?\])|уродженной|уродженой|уродженої)\s+',own,maxsplit=1,flags=re.I)[0].strip()
      if EXPLICIT_MATERNAL_PARENTS.get((img,r['row'],role),(None,None))[0]:
       own=re.split(r'\s+z\s+',own,maxsplit=1,flags=re.I)[0].strip()
     if img>=61 and script=='Cyrl' and any(EXPLICIT_MATERNAL_PARENTS.get((img,r['row'],role),(None,None))):
      own=re.split(r'\s+зъ?\s+',own,maxsplit=1,flags=re.I)[0].strip()
    ref=add(role+'_'+kind,role+'-'+kind.replace('_','-'),raw,own,'Named '+kind.replace('_',' ')+' in banns; presence or residence not asserted.')
    rel(ref,pred,spouse,'Explicitly stated relationship in banns.')
    if kind=='mother' and img>=53:
     # The two explicitly labelled parents refer to the named mother, not the couple.
     gf=re.search(r'\bz\s+ojca\s+(.+?)(?=\s+i\s+(?:z\s+)?matki\b|$)',raw,re.I)
     gm=re.search(r'\bi\s+(?:z\s+)?matki\s+(.+)$',raw,re.I)
     for match,gkind,gpred in ((gf,'maternal_grandfather','father_of'),(gm,'maternal_grandmother','mother_of')):
      explicit=EXPLICIT_MATERNAL_PARENTS.get((img,r['row'],role),(None,None))[0 if gkind=='maternal_grandfather' else 1]
      if explicit:
       assert explicit in raw,(img,r['row'],role,explicit)
       named=explicit
      elif match:named=match.group(1).strip()
      else:continue
      if img>=55 and gkind=='maternal_grandfather':named=re.split(r'\s+i\s+',named,maxsplit=1,flags=re.I)[0].strip()
      if re.match(r'(?:niewiadom|\[obscured\]|\[unclear\])',named,re.I) or re.search(r'\s+i\s+.+?\bz\s+Ojca\b',named,re.I):continue
      gp=add(role+'_'+gkind+'_reference',role+'-'+gkind.replace('_','-'),named,named if not re.search(r'\b(?:z\s+Mostów|z\s+Hruszowy|z\s+Tatar|z\s+Ojca\s+niewiadomego)\b',named,re.I) else None,'Maternal ancestor explicitly identified in the parent phrase; presence or residence not asserted.')
      rel(gp,gpred,ref,'Explicit maternal parent in banns; grandparent of prospective spouse.')
  # No spouse_of assertion: banns are not evidence of completed marriage by themselves.
 assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==expected
 return expected
# Exact marriage date recovery from a distinct source. The original register remains primary;
# the banns record is independently addressable and has its own announcement event.
DATE_RECOVERY={
 (8,'left row 1'):('8d93a93b-7bdf-5dca-b508-eac9b9cfedbf','1820-02-13'),
 (8,'right row 3'):('e885d133-d5b2-533b-bd49-9c1af0dec292','1820-11-12'),
 (9,'left row 1'):('5524aefa-1d69-5ca0-840a-a974e2a0d4a5','1820-11-12'),
 (9,'left row 4'):('9c8657f2-6730-5bd1-9918-15529219986a','1820-11-12'),
}
# No matching surviving wedding entry is currently indexed after 1820. These
# entries explicitly say a wedding was blessed on the stated day, with readable
# names. Blank, cancelled, ambiguous, and severely damaged entries are excluded.
REPORTED_WEDDINGS={
 (83,"left row 3"):"1866-05-28",
 (83,"left row 5"):"1866-08-12",
 (81,"left row 2"):"1864-11-20",
 (81,"left row 4"):"1865-02-19",
 (81,"right row 1"):"1865-02-19",
 (81,"right row 2"):"1865-02-19",
 (81,"right row 4"):"1865-02-19",
 (79,"left row 1"):"1864-02-28",
 (79,"right row 4"):"1864-08-07",
 (80,"left row 2"):"1864-09-05",
 (80,"left row 3"):"1864-09-18",
 (80,"left row 5"):"1864-11-13",
 (80,"right row 3"):"1864-11-20",
 (77,"left row 2"):"1863-02-15",
 (77,"left row 5"):"1863-06-01",
 (78,"left row 3"):"1863-11-22",
 (78,"right row 3"):"1864-03-06",
 (78,"right row 5"):"1864-02-28",
 (75,"right row 3"):"1862-06-09",
 (76,"right row 3"):"1863-02-08",
 (16,'left row 2'):'1826-02-12',
 (11,'left row 4'):'1822-06-09',
 (11,'right row 2'):'1822-06-09',
 (11,'right row 3'):'1822-11-10',
 (11,'right row 4'):'1822-11-25',
 (12,'left row 2'):'1823-02-16',
 (12,'left row 3'):'1823-02-23',
 (9,'right row 2'):'1821-03-04',
 (9,'right row 3'):'1821-02-25',
 (9,'right row 4'):'1821-02-25',
 (10,'left row 2'):'1821-02-25',
 (10,'left row 3'):'1821-02-25',
 (10,'left row 4'):'1821-06-03',
 (10,'right row 2'):'1821-11-18',
 (10,'right row 4'):'1822-02-10',
}
def apply_outcomes(c):
 for (page,row),(target,day) in DATE_RECOVERY.items():
  rid=uid(f'{page}:{row}')
  v=c.execute("SELECT value_as_written,value_normalized FROM record_field WHERE record_id=? AND field_key='reported_wedding_date'",(rid,)).fetchone()
  assert v and v[1]==day,(rid,v)
  original=c.execute("SELECT id,date_original,date_normalized FROM event WHERE source_record_id=? AND event_type='marriage'",(target,)).fetchone()
  assert original and original[2] in (day,day[:4]) and 'obscur' in original[1],original
  c.execute("UPDATE event SET date_normalized=?,date_precision='day' WHERE id=?",(day,original[0]))
  # Date derivation is explicit, not a rewrite of the literal register.
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(target,'marriage_date_banns',v[0],day,'clear','Date recovered from separately recorded wedding outcome; original marriage register literal remains obscured.'))
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(target,'marriage_date_banns_source',f'{REF}, PDF page {page}, {row}',URL+f'#page={page}','clear',rid))
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(target,'marriage_date_banns_record',rid,rid,'clear','Source record UUID for the recorded wedding outcome.'))
 for (page,row),day in REPORTED_WEDDINGS.items():
  rid=uid(f'{page}:{row}');eid=uid(rid+':reported-marriage')
  v=c.execute("SELECT value_as_written,value_normalized FROM record_field WHERE record_id=? AND field_key='reported_wedding_date'",(rid,)).fetchone()
  assert v and v[1]==day,(rid,v)
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'marriage',v[0],day,'day','Gregorian (assumed)','Woloszcza parish banns register, wedding outcome','Voloshcha parish (individual village not established)',None,rid))
  roles={}
  for oid,pid,role in c.execute("SELECT id,person_id,role FROM observation WHERE source_record_id=?",(rid,)):
   if role not in ('prospective_bride','prospective_groom'):continue
   actual=role.removeprefix('prospective_');roles[actual]=pid
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,actual))
  assert len(roles)==2 and roles['groom']!=roles['bride']
  c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':reported-marriage:spouse'),roles['groom'],'spouse_of',roles['bride'],eid,rid,'observed','Explicit completed marriage in banns outcome column; independent wedding register not yet located.'))
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON')
  for p in PAGES:print(p,ingest(c,BASE/'transcriptions'/f'museum-2-20-banns-p{p:02}.tsv',p))
  apply_outcomes(c)
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert not c.execute('PRAGMA foreign_key_check').fetchall()
