"""Selected complete original-register spreads, mixed Latin and historical Cyrillic.
Source literals are never replaced by transliterations. No identity merges here.
"""
import csv,sqlite3,uuid,re
from pathlib import Path
try:
 from .ingest_births import person_name, surname_token, norm_g
except ImportError:
 from ingest_births import person_name, surname_token, norm_g
BASE=Path(__file__).parent
REF='TsDIAL 201/4a/6360 — Voloshcha original births'
URL='https://archium.tsdial.archives.gov.ua/file-viewer/143633'
PAGES={
8833:('1552973','9227f5d8edae6dc7f7b3b5266536cae2ead28401cb9991e0b00501f22d007383',15,'50–51','Latn'),
8839:('1552988','07385a98a298d8e16478122755a2eaea9ac769233f6beb0d9e5be3fbc06fbee2',17,'62–63','Cyrl'),
8853:('1552893','9f6a64621e8c4b3e5e12a7115a24d2a0794f987ca4128a5a1c2ba882da7a5f38',15,'left printed 68 (sequence 86), right 87','Cyrl'),
8865:('1552983','381689c95aa802d65d6507f9194580f9ab1b1a32742d3792a240b40301c1636e',12,'106–107','Cyrl'),
8876:('1552957','cf0f75a534d2555c647e9a8fcc877d7380b0b7c000f42e823e7e47c07308b9d5',12,'124–125','Cyrl')
}
def uid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-original-6360:'+x))
# Explicitly known historical forms, not a translation of verbless kin assertions.
GIVEN={}
for names,canonical in [
('Іоаннъ Іоанна Йоаннъ','Іван'),('Кірило Кірила','Кирило'),('Калиникъ','Калиник'),('Григорій Григорія','Григорій'),('Пелагіи Пелагія Пелагіи','Пелагія'),('Параскевія Параскевіи Параскевіи','Параскева'),('Евстахій Евстахія','Євстахій'),('Василій Василія','Василь'),('Марія Маріи','Марія'),('Анна Анны','Анна'),('Анастасія Анастасіи','Анастасія'),('Алексей Алексея','Олексій'),('Теодоръ Теодора Ѳеодоръ Ѳеодора Феодоръ Феодора','Федір'),('Константинъ Константина','Костянтин'),('Елисаветы Елисавета','Єлизавета'),('Емилианна','Еміліанна'),('Емилианъ','Еміліан'),('Петръ Петра','Петро'),('Панталемонъ Панталемона Пантелеймона Пантелеймонъ','Пантелеймон'),('Францишка Францишки Франциска','Франциска'),('Францишекъ Францѣшекъ','Франциск'),('Михаилъ Михаила','Михайло'),('Симеонъ Симеона','Симеон'),('Даніилъ Даніила Даніила','Данило'),('Евдокія Евдокіи','Євдокія'),('Юліанна Юліанны','Юліанна'),('Февроніи Февронія','Февронія'),('Катарина Катерина Катарины','Катерина'),('Андрей Андрея','Андрій'),('Николай Николая','Микола'),('Никита Никиты','Микита'),('Илія Иліи','Ілля'),('Ирина Ирины','Ірина'),('Агафія Агафіи','Агафія'),('Ксенія Ксеніи','Ксенія'),('Яковъ Якова','Яків'),('Игнатій Игнатія','Ігнатій'),('Ісидоръ Исидора Ісидора','Ісидор'),('Лаврентій Лаврентія','Лаврентій'),('Стефанъ Стефана','Степан'),('Меланія Меланіи','Меланія'),('Даміанъ','Даміан'),('Дамiана Даміана','Даміан'),('Софія Софіи','Софія'),('Татіанна Татіанны','Тетяна'),('Магдалина Магдалины','Магдалина'),('Луки Лука','Лука'),('Антоній Антонія','Антоній'),('Росалія Розалія','Розалія'),('Теодосія','Теодосія'),('Елена Елены','Олена'),('Павла Павелъ','Павло'),('Борисъ','Борис'),('Наталія','Наталія'),('Онуфрій Онуфрія','Онуфрій'),('Гавриилъ','Гавриїл'),('Космы Косма','Косма'),('Адама','Адам'),('Марта Марты','Марта'),('Параскевіи','Параскева'),('Христини','Христина'),('Варвары','Варвара'),('Венедикта Венедиктъ','Венедикт'),('Іосифа Іосифъ','Йосип'),('Іоакима','Яким'),('Филита','Філіт'),('Агнишки','Агнеса'),('Дмитро','Дмитро'),('Максимъ','Максим'),('Людвикъ','Людвік'),('Мацей Мацея','Мацей'),('Харитина','Харитина'),('Мартинъ','Мартин'),('Іона','Йона'),('Евфемія','Євфимія')]:
 for n in names.split():GIVEN[n]=canonical
# Specific surname forms encountered in the register. Unknown or uncertain
# surname stays source-literal until reviewed instead of fabricating a norm.
SUR={}
for variants,canonical in [
('Нечипоръ Нечипора','Нечипор'),('Баранъ Барана','Баран'),('Тершакъ Тершака','Тершак'),('Пинчакъ Пинчака','Пинчак'),('Грущакъ Грущака','Грущак'),('Рыбель Рыбля','Рибель'),('Матикъ Матика','Матик'),('Маликъ Малика','Малик'),('Чайка Чайкова','Чайка'),('Каламонъ','Каламон'),('Стебельского Стебельской Стебельскій Стебельска Стебельскихъ','Стебельський'),('Билинскій Билинского Билинскому','Білинський'),('Павлюхъ Павлюха','Павлюх'),('Левъ Льва','Лев'),('Федека Федеки','Федека'),('Ступницкій Ступницкого Ступницка','Ступницький'),('Евчиного Евчинъ','Євчин'),('Удякъ Удяка','Удяк'),('Терлецкого Терлецкій Терлецка','Терлецький'),('Копача Копачъ Копачова','Копач'),('Вознякъ Возняка','Возняк'),('Бокало Бокала','Бокало'),('Габрышъ Габрыша','Габриш'),('Костырка Костырки Костырчиха Костыркова','Костирка'),('Чередко Чередка','Чередко'),('Дудычъ Дудыча','Дудич'),('Бадецкого Бадецкій Бадецка','Бадецький'),('Кобыкъ Кобыка','Кобик'),('Шакалецъ','Шакалець'),('Мекитякъ Мекитяка','Мекитяк'),('Ивахового','Івахів'),('Кивацкого Кивацкимъ','Кивацький'),('Витрикушъ','Витрикуш'),('Гриникъ Гриника','Гриник'),('Мелько','Мелько'),('Пащукъ Пащука','Пащук'),('Галяка Галяки','Галяка'),('Штокало','Штокало'),('Сподаръ Сподара','Сподар'),('Крупачъ','Крупач'),('Лановый','Лановий'),('Береза Березы','Береза'),('Стойко','Стойко'),('Быкъ','Бик')]:
 for n in variants.split():SUR[n]=canonical
# Deterministic search transliteration, not a purported historical Latin name.
trans=dict(zip('абвгґдеєжзиіїйклмнопрстуфхцчшщьюя', ['a','b','v','h','g','d','e','ie','zh','z','y','i','i','i','k','l','m','n','o','p','r','s','t','u','f','kh','ts','ch','sh','shch','','iu','ia']))
def latin(s):return ' '.join(''.join(trans.get(ch,ch) for ch in w.lower()).capitalize() for w in s.split())
def clean(raw):return [v.strip('.,:;+') for v in raw.split()]
def norm_cyr(raw,surname=None):
 t=clean(raw)
 if not t:return None
 g=GIVEN.get(t[0])
 if not g:return None
 sn=SUR.get(surname) if surname else None
 n=g+(' '+sn if sn else '')
 return n,latin(n)
def latin_surname(raw):
 t=clean(raw)
 if not t or '[?' in raw:return None
 return t[-1]
def cyr_surname(raw):
 t=clean(raw)
 if not t or '[?' in raw or 'незнаем' in raw:return None
 return t[-1]
def pair_surname(raw):
 t=clean(raw)
 return t[1] if len(t)>1 else None
def field(r,key,script):return r.get(key+('_literal' if script=='Cyrl' else ''),'')
def ingest():
 c=sqlite3.connect(BASE/'voloshcha.sqlite');c.execute('pragma foreign_keys=on')
 sid=uid('source')
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Original Greek Catholic birth and baptism register, selected complete Voloshcha parish spreads (1867–1875)',URL,None,'original','Zyyy','Transcriptions and source URLs only; original scans not republished.'))
 for img,(anchor,sha,n,pages,script) in PAGES.items():
  path=BASE/'transcriptions'/f'tsdial-201-4a-6360-births-img{img}.tsv'
  if not path.exists():continue
  rows=list(csv.DictReader(path.open(),delimiter='\t'));assert len(rows)==n
  page=uid(f'page:{img}');link=URL+'#file-'+anchor
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(page,sid,f'Image {img}',link,sha,'transcribed',n,f'Selected complete original spread, printed pages {pages}; {n} children, twins separate. Exact source script {script}.'))
  for r in rows:
   rid=uid(f'{img}:{r["row"]}');note=r.get('notes','');local='Mainych' if 'Mainych' in note or 'Майнчъ' in note else 'Voloshcha'
   # 1871 h3/h28 etc are explicitly Mainych; register otherwise Voloshcha.
   raw={k:v for k,v in r.items() if k not in ('notes','source_uri','image','row','birth_normalized','baptism_normalized','printed_page')}
   transcript=' | '.join(k+': '+(v or '[blank]') for k,v in raw.items())
   c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,r['row'],'birth_and_baptism',transcript,script,'qualified' if '[?' in transcript or '[?' in note else 'clear',note))
   for k,v in raw.items():
    value_norm=r['birth_normalized'] if k=='birth_literal' else r['baptism_normalized'] if k=='baptism_literal' else None
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,value_norm,'blank' if not v else 'qualified' if '[?' in v else 'clear',None))
   events={k:uid(rid+':'+k) for k in ('birth','baptism')}
   for k,eid in events.items():
    d=r[k+'_normalized'] or None;literal=r[k+'_literal'] or None
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,k,literal,d,'day' if d else 'unknown','Gregorian (assumed)' if d else None,r.get('locality_literal') or local+' (register locality)',local,r['house'] if k=='birth' else None,rid))
   # Explicitly annotate later pencil/parenthesized designations as separate
   # source observations, never silently replace original conscription number.
   alternate={(8833,'left row 4'):'232',(8876,'right row 4'):'298'}.get((img,r['row']))
   if alternate:
    try:from .ingest_houses import uid as huid
    except ImportError:from ingest_houses import uid as huid
    era='Numbering era unresolved';did=huid('designation:'+local+'|'+era+'|'+alternate)
    c.execute('INSERT OR IGNORE INTO house_designation VALUES(?,?,?,?,?)',(did,alternate,local,era,'provisional'))
    did=c.execute('SELECT id FROM house_designation WHERE number_literal=? AND locality_scope=? AND numbering_era=?',(alternate,local,era)).fetchone()[0]
    eid=events['birth'];c.execute('INSERT OR IGNORE INTO house_number_observation VALUES(?,?,?,?,?,?,?)',(huid('observation:'+eid+'|'+alternate),did,eid,rid,alternate,local,'later_source_house_annotation'))
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'later_house_annotation',alternate,alternate,'qualified','Later pencil or parenthesized annotation; original house remains distinct.'))
   norm=norm_cyr if script=='Cyrl' else person_name
   surname=cyr_surname if script=='Cyrl' else latin_surname
   original_pids={}
   def add(role,raw,sn,eventtypes,key=None):
    if not raw:return None
    pid=uid(rid+':person:'+(key or role));oid=uid(rid+':observation:'+(key or role))
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-30T00:00:00Z','provisional'))
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,script,None,'Explicit original register phrase; reference roles do not imply presence.'))
    actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0];original_pids[actual]=pid
    for k in eventtypes:c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(events[k],oid,role))
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as_written'),actual,oid,raw,script,None,'as_written','observed',None))
    if sn and '[?' in sn:sn=None
    if names:=norm(raw,sn):
     for val,sc,kind in [(names[0],'Cyrl','canonical_ukrainian'),(names[1],'Latn','latin_alias')]:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,val,sc,'uk',kind,'proposed','Normalized or transliterated form, not original spelling.'))
    return actual
   def rel(a,p,b,k):
    if a and b and a!=b:c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+p+':'+original_pids[a]+':'+original_pids[b]),a,p,b,events[k],rid,'observed','Explicit original source relationship.'))
   father=field(r,'father',script);mother=field(r,'mother',script);mg=field(r,'maternal_grandfather',script)
   fs=pair_surname(father) if father else (pair_surname(mother) if not father else None)
   ms=surname(mg) if mg else None
   ch=add('child',field(r,'child',script),fs,['birth','baptism']);dad=add('father',father,fs,['birth','baptism']);mom=add('mother',mother,ms,['birth','baptism'])
   rel(dad,'father_of',ch,'birth');rel(mom,'mother_of',ch,'birth')
   for fld,role,kind,parent in [('paternal_grandfather','paternal_grandfather_reference','father_of',dad),('paternal_grandmother','paternal_grandmother_reference','mother_of',dad),('maternal_grandfather','maternal_grandfather_reference','father_of',mom),('maternal_grandmother','maternal_grandmother_reference','mother_of',mom)]:
    raw=field(r,fld,script);pid=add(role,raw,surname(raw),['birth']);rel(pid,kind,parent,'birth')
   for fld,role in [('sponsor_1','godfather'),('sponsor_2','godmother')]:
    raw=field(r,fld,script)
    ss=pair_surname(raw)
    if ss and ss.casefold() in ('жена','дочка','uxor','filia'):ss=None
    sponsor=add(role,raw,ss,['baptism']);rel(sponsor,role+'_of',ch,'baptism')
    pat=r'\b(?:жена|дочка)\s+(.+?)(?:\s*\+)?$' if script=='Cyrl' else r'\b(?:uxor|filia)\s+(.+)$'
    if raw and (m:=re.search(pat,raw,re.I)):
     kin=m.group(1).strip();spouse='жена' in raw or 'uxor' in raw
     kp=add('sponsor_spouse_reference' if spouse else 'sponsor_father_reference',kin,surname(kin),['baptism'],key=fld+':named-relative')
     rel(kp,'spouse_of' if spouse else 'father_of',sponsor,'baptism')
   if script=='Cyrl':
    wid=re.search(r'вдова по (?:неб|пок):?\s*([^,]+?)(?:\s*,?\s*а дочка|$)',mother,re.I)
    if wid:
     raw=wid.group(1).strip()
     former=add('mother_former_spouse_reference',raw,surname(raw),['birth']);rel(former,'former_spouse_of',mom,'birth')
   mid=field(r,'midwife',script);m=add('midwife',mid,pair_surname(mid),['birth']);rel(m,'midwife_of',ch,'birth')
  print(img,n,script)
 assert not c.execute('pragma foreign_key_check').fetchall();c.commit()
if __name__=='__main__':ingest()
