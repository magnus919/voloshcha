"""Ingest the visually transcribed 1785–1790 certified Voloshcha birth register.
Names and relationships are explicitly sourced; no name-based identity merges.
"""
import csv,re,sqlite3,uuid
try:
    from . import original_birth_comparisons
except ImportError:
    import original_birth_comparisons
from pathlib import Path
from datetime import date
BASE=Path(__file__).parent
URL='https://archium.tsdial.archives.gov.ua/file-viewer/138212'
REF='TsDIAL 201/4a/953 — Voloshcha births 1785–1790'
TITLE='Extractus ex libris metricalibus natorum, Voloshcha Greek Catholic parish, certified 5 January 1837'

def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-953-births:'+key))
IMAGES={
4368:('1012472','8f9bc8701a4b12c772a6b75517b61e7a911deac6be75513fa6baaccc3550ab51',20),
4369:('1012526','15cc743ab3e5c74a5b7f61bf0fb907975005ab682fb1fe18bd4691ec91194b8f',11),
4365:('1012465','edfdcf655afbd48fd2b9c223389c7ada71078817da1b8f16bfd9934db700f583',8),
4366:('1012477','2d74b1c92c32aec3f12394710b9ff1fd32c5aab1a8e9915c9c108b25a2f42635',18),
4367:('1012456','ca6e8140e1d1b9ced4271199d39ce6dfcbc78fe9a2f2ff39c49b123022d241f2',18),
4317:('1012512','adc1050c55de71e767dd0bc09d731eeb2b54947e4f2f895036438e231d2b1089',12),
4318:('1012513','f13e81b698e4fd7afba50b1bafdb6da29f68edc5d8a36a52e25fb7e13acdf2b5',32),
4319:('1012511','cfb76773a0b21adc93e2731905637d05f3b72c8deb7d8b46f1c41d75f7bb9b0d',19),
4320:('1012519','5fd977e0e750c343048bb7651245ba3fc4fddaaf4c650835485d2ccc983bf0d9',29),
4321:('1012576','4fb5fd2930e0e1e5c1472fa9de9fe2c1a335740e9e633c6f49e9abc2a05c23e9',28),
4322:('1012529','17526806e53a071dc122d77418c40686a5cea9896a7f961b12813777642b2503',34),
4328:('1012467','d6eb64458253eec337a7e54e0fb035d06999cbd7aa2378f1e057f3a8ba712f21',17),
4333:('1012431','aaa091ff6d1d350b069d003131f1e4984e9659638443f6b40538d622fefc8a9b',34),
4334:('1012567','2920abfdc7cd10cc3eec371bfbb0143765868406870d876c193776b93b75b3e3',30),
4335:('1012565','c9065fa1a8421177aba643e1a53451cc424cccb12add1d5486cba40fd86cab31',38),
4336:('1012474','4e539af3255dd9136739a3a1ae2f1ec153c14af04922b34e563300df3e763ff1',38),
4337:('1012496','8dd034958f1049ee51df3d32eeba4b9710d2191069562cf24211abd3ddb4033b',39),
4338:('1012509','3a5529b75cfaf75c5b3d7070875d0b3247282160cce70d7825779fb3bd6a0139',27),
4332:('1012541','96d0d539a9e248a61f796d97fe9301c5d3c16597debf34b22af3ed7f44aafef2',36),
4331:('1012520','d1640254d58a1d9f99cb1cd137c620d4edd445b67bd5f13f1794f443b9ff340d',35),
4330:('1012445','d4efb224ce0ded0e4afc15ac3eddf8ed640440170178f3f3d9bbfcbfcaafee2e',34),
4329:('1012518','e8de8b161375420db592a7bc863bf133a5c243dc8cc1b5fcc7cc1ea99f0994a2',32),
4323:('1012577','4a029904b63d596d406678cd5e3bb3aa15ddf42ae5f94e496516f809e62bef06',21),
}
IMAGES.update({4449: ('1012457', 'a4b6068527b1268b465f1f4c43217aa690ce3af9285a5216f5ef396d7acec6b1', 10), 4451: ('1012575', 'ebd120c8b366991d617aff5afd4e15b5b326e77cea0c578b121753e10fe9d8e6', 18), 4452: ('1012544', '72040f47962bed8b38f17f7cf28020c054ea27d707cc92c4bf6c80247c69af18', 18), 4453: ('1012584', 'f3861a04c260e51531f5c034b55afc2a219d2c48c300cefbf33de28a9454bb31', 19), 4454: ('1012572', 'c8a948c2f7c647e6e09f46c0a4187afe4f5072fc8f572966ab62cf086e07dccf', 6)})
# Explicitly re-reviewed source rows: update the transcription and literal name
# forms on re-ingest, never the identity pointer or source locator.
CORRECTED_ROWS={(4319,'left row 3'),(4320,'left row 7'),(4329,'right row 11')}
G={}
def given(cy,latin,sex,*forms):
 for f in forms:G[f.casefold().rstrip(':')]=(cy,latin,sex)
given('Іван','Ivan','M','Joannes','Joanes','Joannis','Joanne','Joan','Jan','Jana','Iwana','Joanni','Iwan','Iwas','Iwasko','Iwaszko','Johann')
given('Андрій','Andrii','M','Andreas','Andreae','Andrea','Andrzey','Andreuch','Andrej','Andrey','Andruch','Andr','Andrij')
given('Олексій','Oleksii','M','Alexius','Alexii','Alexio','Alexi','Alexa','Olexa','Oleksa','Lexko')
given('Олександр','Oleksandr','M','Alexander','Alexandri','Alexandro')
given('Степан','Stepan','M','Stephanus','Stephani','Stephano','Stephan','Stefan','Stefana','Stefanus')
given('Федір','Fedir','M','Theodorus','Teodorus','Theodor','Theodori','Theodoro','Fedor','Fedora','Fedia','Teodor','Teodora','Fed','Fedko','Fedorij')
given('Василь','Vasyl','M','Bazylius','Basilius','Bazylii','Basilii','Bazylio','Wasyl','Was','Baz','Bazyli')
given('Григорій','Hryhorii','M','Gregorius','Gregorii','Gregorio','Grzegorz','Gregori','Hryc','Hryn','Hrycko','Hrechory','Hryhor')
given('Петро','Petro','M','Petrus','Petri','Petro','Petra')
given('Микола','Mykola','M','Nicolaus','Nicolai','Nicolaï','Nicola','Mikolay','Mykolay','Mikolaja','Nikolaj','Mikola','Mikolaj','Mykola','Nikola')
given('Микита','Mykyta','M','Nicetius','Nicitius','Nicetus','Mikila','Mikili','Nicetae','Nicetas','Myketa','Mykity','Niketa','Mikita','Miketa','Mykita','Mikota')
given('Яків','Yakiv','M','Jacobus','Jacobi','Jacobo','Jacob','Jacko','Jacoba','Jakob','Jakow','Iakow','Jaków','Jakub')
given('Михайло','Mykhailo','M','Michael','Michaelis','Mich','Michail','Michaeli','Michaelii','Michailo','Michalko')
given('Гавриїл','Havryil','M','Gabriel','Gabrielis')
given('Ілля','Illia','M','Elias','Eliae','Elia','Ilko')
given('Дмитро','Dmytro','M','Dimitrius','Demetrius','Demitrius','Dimitrio','Demetri','Demetrii','Demitryus','Demitry','Demitriy','Demytr')
given('Семен','Semen','M','Simeon','Simeonis','Simion','Symeon','Symeone','Semionis','Simeoni','Simeone','Semion')
given('Станіслав','Stanislav','M','Stanislaus','Stanislai','Stanislao','Stanisław')
given('Данило','Danylo','M','Daniel','Danielis','Danieli','Danylo','Danito','Danyto')
given('Лука','Luka','M','Lucas','Luca','Lukas','Luczi')
given('Йосип','Yosyp','M','Josephus','Josephi','Joseph','Jozef')
given('Антон','Anton','M','Antonius','Antoni','Antonii')
given('Даміан','Damian','M','Damion','Damiani','Damianus','Demian','Demion','Domian','Damian')
given('Прокіп','Prokip','M','Procopius','Procopii','Procopio','Procopij','Prokop','Prokip')
given('Павло','Pavlo','M','Paulus','Pauli','Paulo','Pau','Pawlo')
given('Гарасим','Harasym','M','Harasimus','Harasimi','Harafirimus','Harasymus')
given('Кирило','Kyrylo','M','Cirilus','Cyrillus')
given('Климент','Klyment','M','Clemens')
given('Костянтин','Kostiantyn','M','Constantinus')
given('Онуфрій','Onufrii','M','Onofrius','Onuphrius','Onuphrius','Onufry','Onufryus','Onufrius')
given('Йоаким','Yoakym','M','Joachimus','Joachim','Jakim','Jakym')
given('Максиміліан','Maksymilian','M','Maximilianus')
given('Матвій','Matvii','M','Matthias','Mathiae','Mathii','Mathias','Matthei','Matwij','Matwiy','Matvij','Matfiej')
given('Марк','Mark','M','Markus','Marcus','Marko')
given('Гнат','Hnat','M','Ignatius','Ignatii')
given('Леонтій','Leontii','M','Leontius','Leontii')
given('Юрій','Yurii','M','Georgius','Georgii','Jurko','Iurko')
given('Владислав','Vladyslav','M','Vladislaus')
given('Никодим','Nykodym','M','Nicodemus')
given('Варфоломій','Varfolomii','M','Bartholomeus')
given('Каспер','Kasper','M','Gasparus')
given('Феліціан','Felitsian','M','Felicianus')
given('Захар','Zakhar','M','Zacharia','Zacharias','Zacharius')
given('Войцех','Voitsekh','M','Woiciech','Woyciech')
given('Альберт','Albert','M','Alberto','Alberti')
given('Борис','Borys','M','Borys')
given('Пантелеймон','Panteleimon','M','Pantelemon','Panteleimon','Pantaleon','Pantaleonis','Pantilemon','Panthelemon','Pantilimon','Pantelemonus')
given('Анна','Anna','F','Anna','Annka','Anka','Ana')
given('Марія','Mariia','F','Maria','Mari','Mar','Maryja','Maryszka','Maryya')
given('Маріанна','Marianna','F','Marianna','Marian­na')
given('Катерина','Kateryna','F','Catharina','Catharyna','Katarzyna','Catharinae','Katharina','Catarina','Katar','Kat','Kaska')
given('Олена','Olena','F','Helena','Hellena','Helene','Olena')
given('Феодосія','Feodosiia','F','Theodosia','Thedosia','Teodosia','Theodofia')
given('Настасія','Anastasiia','F','Anastasia','Anastazia','Anastazya','Nastazia','Nastazya','Nasthasia','Nasthazia','Nastasia','Anasthasia','Anasthasya')
given('Параскевія','Paraskeviia','F','Parascevia','Parasceva','Parascewia','Parascewa','Parascavia','Paraskeva','Parascewa','Parasceviae','Praxeda','Paraxeda','Praseda','Paraseda')
given('Пелагія','Pelahiia','F','Pelagia','Pellagia','Pelahia','Plagia','Pelazia','Palag')
given('Єва','Yeva','F','Eva','Ewa','Jewka')
given('Тетяна','Tetiana','F','Thatianna','Tathia','Tatianna','Tatiana')
given('Ксенія','Kseniia','F','Xenia','Xenka','Xeska','Xiczka','Xiska')
given('Магдалина','Mahdalyna','F','Magdalena','Magdalenna')
given('Агнеса','Ahnesa','F','Agnes','Agna','Agniga')
given('Агафія','Ahafiia','F','Agatha','Agafia','Ahasia','Haska','Ahafia','Ahaphia','Hafia')
given('Євдокія','Yevdokiia','F','Eudocia','Eudofia','Eudokia')
given('Юстин','Yustyn','M','Justyn','Justinus')
given('Юстина','Yustyna','F','Justyna','Justina')
given('Февронія','Fevroniia','F','Feuronthia','Fewrona','Feurona','Fewronia','Jewrona','Fewrona')
given('Варвара','Varvara','F','Barbara','Varwara','Warwara','Barvara')
given('Софія','Sofiia','F','Zophia','Sophia','Sofia','Zofia')
given('Марта','Marta','F','Marta','Martha')
given('Лев','Lev','M','Leo')
given('Атанасій','Atanasii','M','Athanasius')
given('Мартин','Martyn','M','Martinus')
given('Луція','Lutsiia','F','Lucia')
given('Асафат','Asafat','M','Asafat')
given('Єлизавета','Yelyzaveta','F','Elizabeta','Elisabeta','Elisabetha','Elzbieta','Elibieta')
given('Юліана','Yuliana','F','Juliana','Julyana')
given('Тимофій','Tymofii','M','Thimotheus','Thymotheus','Timotheus','Tymotheus')
given('Остап','Ostap','M','Eustachius','Eustachio')
given('Роман','Roman','M','Romanus','Roman')
given('Єремія','Yeremiia','M','Jeremias')
given('Лаврентій','Lavrentii','M','Laurentius')
given('Кузьма','Kuzma','M','Kosma','Kosmian','Cosmian','Kozma','Cosmas')
given('Февронія','Fevroniia','F','Teuronia','Teurona','Feuronia')
given('Христина','Khrystyna','F','Krystyna','Christina','Hrystyna')
given('Євфимія','Yevfymiia','F','Eufemia','Eufimia','Jefimia')
given('Текля','Teklia','F','Tekla')
given('Регiна'.replace('i','і'),'Rehina','F','Regina')
given('Єфросинія','Yefrosyniia','F','Jefrosynia','Eufrosinia','Jefrosinia')
given('Томa'.replace('a','а'),'Toma','M','Thomas')
given('Себастіян','Sebastiian','M','Sebastianus')
given('Тереза','Tereza','F','Teresa')
given('Амвросій','Amvrosii','M','Ambrosius')
given('Розалія','Rozaliia','F','Rozalia')
given('Макрина','Makryna','F','Makryna')
given('Мотря','Motria','F','Matonia','Matrona')
given('Ісидор','Isydor','M','Isidory','Isidorus')
given('Юліана','Yuliana','F','Julyna')
# Known recurring surname variants: proposed normalization only. No marital
# surname becomes a maiden name; the original role phrase remains intact.
S={}
def sur(cy,latin,*forms):
 for f in forms:S[f.casefold()]=(cy,latin)
sur('Нечипор','Nechypor','Necypor','Nieczypor','Nyczypor','Necypora','Necyporowa','Necyporka','Nieczyporka','Nyczyporka','Nieczyporowa','Necyporow','Necyporowna','Necypyr','Nechypor')
sur('Гвоздяк','Hvozdziak','Gwozdiak','Gwozdziak','Gwozdiaka','Gwozdziaka','Gwozdianka','Gwozdiaczka','Gwozdiakowa','Gwozdiakowna','Gwozdziakowna')
sur('Грущак','Hrushchak','Hruszczak','Hruszczaka','Hruszczakowa')
sur('Тершак','Tershak','Terszak','Terszaka','Terszakowa','Terszaczka','Terszanka','Terszakowna')
sur('Павлюх','Pavliukh','Pawluch','Pawluchow','Pawluk','Pawlikow')
sur('Лев','Lev','Lew','Lewa','Lewow','Lewowa','Lewowna')
sur('Сте́бельський'.replace('́',''),'Stebelskyi','Stebelski','Stebelska')
sur('Пінчак','Pinchak','Pinczak','Pinczaka','Pinczakowa','Pinczakowna','Pinczaczka')
sur('Феденко','Fedenko','Fedenko','Fedenkow','Fedenka','Fedenkowa')
sur('Микитяк','Mykytiak','Mykitiak','Mikitiak','Mykytiak','Mytiak')
sur('Каламон','Kalamon','Kalimon','Kalimoni','Kalamon','Kalamoni')
sur('Танчин','Tanchyn','Tanczyn','Tanczyna','Tanczynego')
sur('Баката','Bakata','Bakata','Bokata','Bakatowa','Bokatawa')
sur('Терлецький','Terletskyi','Terlecki','Terlecka')
sur('Гудима','Hudyma','Hudyma','Hudymawa','Hudymy')
sur('Гаврилко','Havrylko','Hawrylko','Hawrylow')
sur('Сидорак','Sydorak','Sydorak','Sydora')
sur('Крупач','Krupach','Krupacz','Krupacza')
sur('Мелько','Melko','Melko','Milko','Melka','Melkowa')
sur('Ланів','Laniv','Lanowy','Lanowa','Lanow','Lanowna')
sur('Чайка','Chaika','Cayka','Caika','Czayka','Cayki')
sur('Білінський','Bilinskyi','Bilinski','Bilinska')
sur('Петрущак','Petrushchak','Petruszczak','Petruszczaka')
sur('Удя́к'.replace('́',''),'Udiak','Udiak','Udiaka','Udiaczka','Udiakowa')
sur('Дудич','Dudych','Dudycz','Dudyc','Dudyz','Dudyzowna','Dudycza','Dudyczak')
sur('Стецюк','Stetsiuk','Steciuk','Steciukowa')
sur('Бадецький','Badetskyi','Badecki','Badeckich','Badecka','Bedecki','Bedecka')
sur('Кульчицький','Kulchytskyi','Kulczycki','Kulczycka')
given('Франциск','Frantsysk','M','Franciscus')
given('Франциска','Frantsyska','F','Francisca')
given('Лонгин','Lonhyn','M','Longin','Lagin')
given('Адам','Adam','M','Adamus','Adam')
def norm_g(token):return G.get(token.casefold().rstrip(':,.;'))
def norm_s(token):
 token=token.strip('.,:;')
 if not token or '[' in token or token.casefold() in {'de','e','ex','a','z','filia','filius','filii','nata','parente','uxor','consors','zona','corka','diak','patre','mater'}:return None
 return S.get(token.casefold())
def raw_surname(token):
 return bool(re.fullmatch(r"[A-Za-zÀ-ž'’-]+",token)) and token.casefold() not in {'de','e','ex','a','z','filia','filius','filii','nata','parente','uxor','consors','zona','corka','diak','patre','mater','rndi'} and not norm_g(token)
def surname_token(raw):
 t=raw.split()
 if t and t[0].casefold().rstrip('.:') in {'r','rdi','rndi','jm'}:t.pop(0)
 return t[1] if len(t)>1 and raw_surname(t[1]) else None
def surname_guess(token):
 # Proposed transliteration only for otherwise unmapped historical Latin
 # surnames; keep the exact spelling as a searchable Latin alias.
 if not token or not raw_surname(token):return None
 if known:=norm_s(token):return known
 v=token.casefold()
 for a,b in [('szcz','щ'),('cz','ч'),('sz','ш'),('rz','ж'),('ch','х'),('dz','дз'),('ia','я'),('ie','є'),('iu','ю'),('ci','ці'),('si','сі'),('ni','ні')]:
  v=v.replace(a,b)
 alphabet=dict(zip('abcdefghijklmnopqrstuvwxyz',['а','б','ц','д','е','ф','г','г','і','й','к','л','м','н','о','п','к','р','с','т','у','в','в','кс','и','з']))
 alphabet.update({'ł':'л','ą':'он','ę':'ен','ó':'у','ś':'сь','ć':'ць','ń':'нь','ź':'зь','ż':'ж','h':'г','y':'и','i':'і','j':'й','x':'кс'})
 cy=''.join(alphabet.get(ch,ch) for ch in v).capitalize()
 if not re.fullmatch(r"[А-ЯІЇЄҐа-яіїєґ'’-]+",cy):return None
 return cy,token

def person_name(raw,surname=None):
 parts=raw.split()
 if parts and parts[0].casefold().rstrip('.:') in {'r','rdi','rndi','jm'}:parts.pop(0)
 if not parts:return None
 g=norm_g(parts[0]); s=surname_guess(surname) if surname else None
 if not g:return None
 return (g[0]+(' '+s[0] if s else ''),g[1]+(' '+s[1] if s else ''))
def referenced_name(raw,mode):
 # Strict explicit grammar; no inferred relationship when surname is unclear.
 if '[unclear]' in raw or '[?]' in raw:return None
 t=raw.split()
 if len(t)<3:return None
 if mode=='father':
  if not re.search(r'\b(filia|filius|nata|corka|ex patre)\b',raw,re.I):return None
  rest=t[1:]
  while rest and rest[0].casefold() in {'filia','filius','a','ex','de','patre','nata','corka'}:rest.pop(0)
 elif mode=='spouse':
  if not re.search(r'\b(uxor|consors|zona)\b',raw,re.I):return None
  rest=t[1:]
  while rest and rest[0].casefold() in {'uxor','consors','zona','rndi','r.'}:rest.pop(0)
 else:return None
 if len(rest)<1 or not norm_g(rest[0]) or norm_g(rest[0])[2]!='M':return None
 # Only named, confidently recognizable given names; retain unknown surname as
 # literal evidence if present rather than pretending it is a normalized name.
 second=rest[1] if len(rest)>1 and rest[1].casefold() not in {'filia','nata','mater','uxor','consors','zona','corka','de','ex','e','z'} else None
 return ' '.join([rest[0]]+([second] if second else []))
def precision(v):
 assert len(v) in (4,7,10)
 date.fromisoformat(v+('-01-01' if len(v)==4 else '-01' if len(v)==7 else ''))
 return {4:'year',7:'month',10:'day'}[len(v)]
MUSEUM_URL='https://kamenyar.info/wp-content/uploads/2025/01/2-22-stysneno.pdf'
MUSEUM_REF='Voloshcha school museum 2-22'
MUSEUM_TITLE='Liber natorum, Tom II, Voloshcha Greek Catholic parish, 1807–1821'
MUSEUM_PAGES={
42:('42','09939aa2da62743e583479d5daccebe8addd5ed26c0461b8297b91ec933fed1c',15),
43:('43','3b0445aa4b879e5db130e2e606a1ec95935a61a7644565d7b31705b74293c89a',13),
44:('44','b250d1a6469b64d66fb48e5ab0e304e9bcea157b31dd9d325cde42098ed5cac3',12),
45:('45','9925248e6534568066c112c5e69be72860136a832e21c202d0118e0b20d6c0f1',13),
46:('46','74836aa0c5ea3d4aecde50d22f6fa521d2a53f6fa21a56d2dba9a6e188fdabe9',14),
47:('47','530c2f199822f1d21939a3509cb92911f73714adaa22bd50d94acd47fb4dbe2b',13),
48:('48','bed2fb11b322750d2e3d50fe865cb8a4ef6c7d6d283f6ce3a68ad82a6f0c854f',16),
49:('49','f390bfac6b644575d12c9da21e6f4f5a47b02e8153d7f74f08463957c46dc9c8',18),
50:('50','52aa0eb5b8fb8a6fd9d2c1024e0e0ba1f2cbef3566a285d404ae384a73071c3c',7),
39:('39','553d993ce7374d89757efe9e8e463745f2da77c3a6b997b09921f5cbe0cef498',12),
40:('40','468a4fae288ebff402109011eeacfe2fe60991385b2ab7b5855a03c81df1d65e',13),
41:('41','e604443721617e3823e84945b989533bcbf2e3aa6b5188ee33e2782c2a52163b',14),
37:('37','93fe8257fa21725e3b133621d076e3990dc4df025664ed98f8a247863ef3804e',11),
38:('38','83be7bdb085b486d642e8cc526e6a8e42caf2aa4bcfeaf455fb13c0db2d0f4a8',13),
34:('34','5d655ef97b147c8609f09e0c067c0b1e8f7c0e26733155e6cdd8b528d09c1373',12),
35:('35','6bf2f60c7959d52946d953d91eb1c14dfbd93bd709419cbbce0d8ba181419137',12),
36:('36','d90f0556ca467c71ffebbaff50b0f69bee82acb2cc605eb91365f0372d156274',14),
32:('32','671f0c8f50d748e3d942a65c35c6de517f4cf10cc76c4cbc5aacfbf971c8e4f3',12),
33:('33','f963ba1159ad935bf5a00ca7bee8ad49a26219469e4f8eca59dcc678e2081ec7',11),
30:('30','0f7b12782350ee174a89e06c8ee290b8911ddafb3527fc457ca69ce53f06d0f0',13),
31:('31','404a2aeb14d15c8982eb7dd028c2ef9c67e885ae15d5246b897ab038d322b65d',12),
27:('27','8485db98a29d81591ff0c09970b07b44776dbc3d9eed1870bc7ba788181be445',12),
28:('28','91cbdca3af33b6c6c65e7f3523f2c325b1e9a2c869dc72d49acb98d8353a3287',14),
29:('29','f181b30c327dadac1c34cc6a678a1fbef5f122013ac04490b5e96b4e4452cb08',12),
26:('26','040c95d14a01786cb517fad257ce8fa78722fe20842734bbd53c87d91455753c',13),
22:('22','6e12e5b6a56e16263c271f3203318584bac1448feac1855fdee868fa5474120a',16),
23:('23','9035f8500e30079de0ade3031bf5a781f42b786817302cea68b955b6f960a562',15),
24:('24','726c21e4fceadc351f887050f886648193ce80562a1f448533a4c4c1784860ae',13),
25:('25','43a859ec8714fc36c24035d935690f33bb0b4fe69bb2e588902a913563c76156',14),
18:('18','c44a3c11b078ecea16acca652e1d5d8eef801fc5fea9772c55d44701dff1adc4',16),
19:('19','614e848f750574b01d2beafacab83b8a6976eb4622cc6f11f310a5baf37e6d6a',16),
20:('20','d5d7c755a517480fabd4c1578cbd98f47183d8ad63f539f23ca5c75e518cf53e',17),
21:('21','26e139775896276247ba4a94f218e7372552417a7d2677f6a700fc8b969a928b',16),
15:('15','9a5cab281a99fe9b7e3a118ccce7304b7d047efac2adc6980d399645e8b97b91',17),
16:('16','9df9dc87e11c86f9233c9f4899e800b28370c82d509700b04663c8cca9e47afb',15),
17:('17','df7020747cf1e0caa09cc46ceecbeba1d57564bfe176466f98ca71c39c1d61af',16),
13:('13','b812ccf23f8ece4124a70a138e262a811753fa39f9c696f5ff3f6985b42c230a',16),
14:('14','a87e93dd26dfabf5802f441e172a790a28b36207d89f965c017413a7cd07b4bd',16),
11:('11','2f3572db30e7e6f2d25cd709533404c40b8b97ba2a96098893f45c43fd386bc8',17),
12:('12','5f65c6867d640dc4233cf7457b768ee594b339fe883d59542fe5879570aa7892',16),
8:('8','bb8b26e8830166808b3cf2967f4d72570d2f28d5792b684391ed347398097736',16),
9:('9','b4f8c0f22f744a22eea85a0469fbe4afa3c83d1b379e295c85f53bcf601dc812',15),
10:('10','1dfab890e5d1ac398d4ec6b285beae844aca420ec93eebc0c612e23e827bdd2d',16),
4:('4','c635582c4e0102c2235b74aa992d554e1c06242c8e7f812f312c1c5c74e9d3b4',7),
5:('5','ac10558f9dfb80ff9d225b3742b6a25f351ef16f6e1edac3f8beeb975b540e30',16),
6:('6','72f97e7433c24bec6a8506dbe6564f447bb646222a97d0a36ec73a2d3870ef47',16),
7:('7','8f33c72cbc7aa9faeed1bb667be666ef9e8ab3a33fd18d582843f47510a28e58',16),
}
MUSEUM23_URL='https://kamenyar.info/wp-content/uploads/2025/01/2-23-stysneno.pdf'
MUSEUM23_REF='Voloshcha school museum 2-23'
MUSEUM23_TITLE='Liber natorum, Tom III, Voloshcha Greek Catholic parish, 1821–1834'
MUSEUM23_PAGES={
40:('40','61786c41619613c141eb28b11d4ddc917b64b116a45da1a4580e8a0537a80e30',15),
41:('41','e6ea4d286c2c03be06896c7670a4144b33513ab5947c06f3d9c2ab92c70da40c',13),
42:('42','514787b6f7b124de29ee518cd877dd90e6541ebd807f1ce7e926101807f81e53',14),
43:('43','1e8cb83a06fe920c23f02ae364efb910f7fc477aec02d9bcab585e051eb42a07',14),
44:('44','45a2147742968c869fb1b0dcc1d4b49a566dc6ac4dd5b61213c1ee58a47aaba7',14),
45:('45','7a4358c72302746b92fe33872ff9deb956b4c1b42f8f2dd5a9cd7b86d5b7871c',15),
46:('46','c2e3b9e763d09b9ab2aeccfa0ddefaf942d8c59fc3cb67e5dd6675d134ddd1b4',13),
47:('47','bc077bada5d1d797c419c41b22413a9c0b080abc04cfa15ec6684554d946ba6c',14),
48:('48','b47bdf4e4ca36ae3efed1bd7753b15d88e54b5a8ac380d95b1b8f0b339c9fdb9',14),
49:('49','8f6a9a111048a763d4937c0e9de73a848cca75d5a8507095d2658bc0cd591d7a',14),
50:('50','beef0e6224f7be7fbd7fbd9e150fe10a17ea3eb7a0df6ba7b0c0e88e43018567',2),
37:('37','afd71e12f2321510f79aae850e6e407d6d965c2f60b99ab390fc8ca93002ed53',14),
38:('38','e0f7fc405585ee3ecaee7eec16e4c8bcbf9a96068ce11288a96fc42e92bcd7b6',14),
39:('39','e50919bb2107be74a7d1de82e503b10f22d8484fae1969b0896a879ce4f9e6f6',13),
34:('34','80ff5508134995238f9fdedf3a3c610de93497d947b8fdab0e5212c337f59ebf',18),
35:('35','943898f3898db6a9b1edefde914520d8e5326d63db6fe0278a0a51a71140831c',21),
36:('36','81b5d316bb405882a32fa53da3623c8477b092b710029f77cdcc8bae57a3e4fc',11),
31:('31','e26cbe50f37b79b1c0e49af7c2ea5edb4058e55a4ad0189049bc4c3a206a5d69',12),
32:('32','331b3983216f7648f614284b4d520deb6228032369115b8d1f412b894ae2c816',13),
33:('33','762b6db7ee872cfc97e062da116464d4a876f0e82f88f149ef8e494d06095ccc',14),
29:('29','9ee151c021fe626f1f8db75e952a59924ccf267dc9928d31ba84533f8e564fa8',12),
30:('30','19f7766a0202f500074856d74fe26353f4c4d43a62fe60892a20671c423c8f58',14),
26:('26','f4aa357d11ff5955d7c36d677c23b85ec5d8d7d725b733ffe2b9e8c56becc7a0',11),
27:('27','e0d77dd6b9493f243efd7a2d930c8b7e980c3074f7b581043e3ac621d1589baf',12),
28:('28','4bc23f2896cf97c3b90c933e7a8096ceedaa91f9f6478f4f079ccbabd589cb7a',12),
24:('24','b5404b87f63d7a013f9b7e93f4f11cfbbb78bcfa9025ef7b959f2eb7a207227a',12),
25:('25','ba0f9a15b45a942ba487eab7ca7345247cbd5ce0f0b1f7c0579c5fda51cd92e8',13),
21:('21','387b4388191e3c6a332b2f943beb42d4c0abc3d4a2749c79827e24979edb1485',14),
22:('22','3c6444ab65232b7474ac6140abcfe77075810274df35bcaa8c1279daea0824e7',12),
23:('23','12438a819fe59e46e0359048228d2dc19d0bb715c4985032794c43a82835d62d',12),
19:('19','4ec42f369463fda6c65744414c2cb5e04022739ffb80bcabc0b9be439e909cc2',13),
20:('20','5d8ef350c8e0125799d246ab96c1e8517acc0b21e0a0552917eb2b69690d1689',14),
17:('17','d0716c1ad96ce7485c051ecbd2ddd174589d36d2f82713880a7202a3d005356e',12),
18:('18','5b98f2dadef2a5bcc7b3eaa0df3b480f86ae2ef569ba91b89723fc89cecceb99',14),
14:('14','89b136328bf88fb1dd186e52220d8cb9b67fe39399f32feb6b3dc1e585a76f40',13),
15:('15','bd3cf9f8765971310b4c6008782d875961496f30aeda29a407f3ee40857015d5',13),
16:('16','f873861b8c9d8299c3f000ed370d7a7427b28afd27ff76e2bae9810826168445',12),
12:('12','dc744e346c2f6167d39edf00ab599bfa4a7cf488e09633751370da5987957470',14),
13:('13','8a498cafd6c5a7ab0633107c1f60777aee6eb8346aec2e942c55577c21659a42',14),
10:('10','2be0df4dda95d84d6eda91a23aefdeeca6b873c3d6a66bcb2ff604e725a1aaa6',11),
11:('11','32f09049cbd945155b4e07867e07466ff338c896d36ed218a75538e5e744c345',13),
8:('8','1b339efa16465cd28dd1a37d2fd2a2c3a85b88ff00bca642b5d3abdbf33f0d58',12),
9:('9','e1ae7ff1939a5ae21a1c3f5b06099e27239cd907d11840e6bb1121af807721eb',13),
6:('6','cf5f0f337ee2293ce3efcc1ead70595a3697279e3e6ad47bead0990369272f5e',13),
7:('7','2dea00276698d577f90028599b42aca4d05161f46962bef23e4ce76db9a1d529',12),
5:('5','2c4f1856c7030ecbb1a0cd795a7768460502e0f4e49ac22115e2e98d4d8d6e91',14),
3:('3','11739e5c5829e97c88a40b7751dd4b02c4b535f2c8749efdd42708a39fd80995',6),
4:('4','7fcd36c9e6934265c144b0179889e394ef75a1074e385202e5853e4b25470a7a',14),
}
MUSEUM24_URL='https://kamenyar.info/wp-content/uploads/2025/01/2-24-stysneno.pdf'
MUSEUM24_REF='Voloshcha school museum 2-24'
MUSEUM24_TITLE='Liber natorum, Tom IV, Voloshcha Greek Catholic parish, 1834–1842'
MUSEUM24_PAGES={47:('47','c73f21333f897a665eaf598f32d82e4f3adc562dddb554271511bfe895958cd8',6),48:('48','e47512e44483016098b72bc7a21612d56e5f04262769c2a5a34877477c5ba6a1',1),3:('3','5c1e94388d6336d5b58b225a5a12c556a32d99f515e135de4f137837b5692885',6),4:('4','434433f94e5c6e96b967465ed84678b2b4d6214c85b4754a1762d2c0729a7a4c',13),5:('5','6d2af26d70156c204a78c5c4b0b97028b45b73e441f03455ce5739d41b796230',12),6:('6','dc870d0cb91303fe40437c6cb1d76b51498b08ce28b528d977e5899cba1b0cb2',13),7:('7','29b436ffa425d6e584b718201914e8c915603848f73fdc6488f8035f8841d184',14),8:('8','0695db75b9112b9e280964e9d2b2348020f82c9bc7b227b330fc107af973f38e',13),9:('9','d5e12b5ca0770d58d7da83b91d06fb4de4ba990ade84bf30fe1ae2a39a225356',14),10:('10','1666b9887ed44c282fd37579a7b0ce29b45ef7f81189366e630f026d72a5be71',12),11:('11','d549491b64557f81c3bbb1c577481b87068e2d93fcee1118b58ee790db2ba239',13),12:('12','97f4016e83373e6c5561fbc03d3db3b4cf3da632a840177b25909ce8b983e698',13),13:('13','1b338d40564968afcfbf40aac054c451e9e9fe85f644531fe3452d857e23aa29',14),14:('14','18952c95be667bee8495ef68bde234af2e0eb6af184c1b5b1abd0b792be59e0e',17),15:('15','ec659d4b12c50290ee329434daf2299c9e5060506734dde988824f2703dfa4e1',22),16:('16','6dbf955b4dadb40bba65866ab0973b6bcadee297fcfa87731d5c006d48d8cd94',10),17:('17','5d3fcb39dcfe04015322336403baf76fdd9c5f72c43e67f66a0081df27309cd2',16),18:('18','838c8e15aa8e0bb45ee70b767504748c4eaf3ea1bac021497d22080df97a851e',15),19:('19','5fcfbfc303dc4429e45a5e86ba8b635382cb61d388b5c955b1e40b0ae3e7ce54',13),20:('20','65717115ee263e57c7c230d88a5e5d2130696a391645142855bc9406cf452423',12),21:('21','2677bb9ce3324085d650d0567f4864d6f8a0acdfbee42a9f2527a6420db38569',7),22:('22','7237aad6a5470d28f7e4372d5f599d7106f1a745592114255f566613aad17f6e',7),23:('23','560d29daf9c8414616e61f3be9c6e6310818058b7884055d4c19dceda3ac3a7c',7),24:('24','184e8a1207ca50db68a9300ebf1ced311fd3a3b6e86732ffbb856cc3fe3cd4d6',6),25:('25','5b870a730dbef7c009eb21381ac285fdcb5c5dbcb1fde8dfdee612732653d61a',6),26:('26','6a369cb088356e733fa419e67a5a680e246408245381ccaea909d37cc5f2d56c',6),27:('27','7d10f1f15211fe6810d7c0bbf8425031d062eb8c29619f765643fca1ff1c77c8',6),28:('28','f3a12599d77855f404fd0d675d5b83935924075f2c628316c6bc0fdc2d5c9e7e',6),29:('29','7bcf76e9e5435cd6fe716c95e27eb3fa368c5ea28fa97a6db6af64c228218a79',5),30:('30','7917d6bcceefe8dfef504e56358e37d81f25cd1b04eebb2dcbdbd4e24ef4aec0',6),31:('31','cca41cbf1f196494432cd0bb378c20e95aeff5506f0c41cb1f6afbf46ac5a0dc',6),32:('32','cc07eb0ffed0241ece381dbde261c129b9ab07c8b5d4faaf86db3cdf3be357af',6),33:('33','dd39c48c237c16ce264771ac16dadfbb64a0f8df02b4ee42533e12a9bf4ce343',6),34:('34','615704b7420d332d25041d3689fee130e0daaf7a07546d238e9ec4c3cbcaa896',6),35:('35','671755b3fa636d26bea5191585d432b4b8d5dcc61342467c174cbb662d97de24',6),36:('36','53e71e10a7134b015d307cf74bf343842ca941d62783702f10e1b5a321f91a54',6),37:('37','aeb5621b462fa8992ffb356fc61d9d8031c7ceebdeda8e12599d9941cc5c0e6c',6),38:('38','2666e2125567c94052a217091fe7185c579bfd54a00743a8ebcb3f8bc1cc6fbb',6),39:('39','5f977e426e442bd094c997decc80d12651b77cf4e3df7fb61108a2b9cfb3d024',6),40:('40','68113d4040c863983d42c37d25aef086088f5bdb4388dbc6886c7e0689a53594',7),41:('41','dcca2509db54b23dc2913acdea42486078d47c050a00bd842089465b0842a277',6),42:('42','6fcb67af79f8a1b8a3ce2ece975b7d91589900333aa8a223c79201e89e4a1d13',7),43:('43','d332291b45755b415ca0b26913584f652f46c972787fbdf663477ee152ec8cc1',6),44:('44','352a460f72164782ee78e5e69eece63cf59063d10b7d9c80d750a63b0f56958c',6),45:('45','e870450a171f56977510fe1f9f91b5b9d2ee130c8ba563640f251603092871f2',6),46:('46','0931c845198b9e45d85c4b1ac4f1265dac6c8f9d69dd04398a7eb53341df64ef',6)}
GAP954_IMAGES={4566:('1011700','56c6c36bf65633cad44a03ee8d5115901d27ca1cb06cc0deb597c3a6505fb3c3',6,6),4567:('1011767','9e3e7f396ebe0190fedfe75f478a4a0d563d9e058caff8421b96ab80191acb7a',7,7),4568:('1011672','63a349ee4e45794bd9e1b73737615f0a24c03872c69b906b1bc73f06c722400a',1,1),4562:('1011702','9f8d07379bbcded3db4f7b030f69d94962f5d979a55c167351f9c1fdbd5cc069',3,6),4563:('1011712','6099907ec92b8f923cbe917d06f2606221bced381732767460b9c8e86f496710',7,7),4564:('1011696','654e1f5a2eaab6febbfebe8be35862b565fa29021278da988895f894809251ac',7,7),4565:('1011740','446e2507ac50572e55eebd6485c4218f1dec1777193fc69c6f5f88c1468f6fbe',6,6),4541:('1011675','185e9d4ffecbffaa9397f466c1323e2ffa644962a66a2218d2c7ed814b151488',1,9),4542:('1011736','b5087564032239aa818cac782c82ed4ba935ef0e884626965f815c39d098d7df',5,8),4472:('1011754','9c95a36da8644910da00d0c5059047094cb07926f795389b2867846fff959353',14,15)}
def parallel_uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-tsdial-201-4a-953-birth-parallel:'+key))
MARIA_RECORD='33fc2758-5d5b-5d2a-b844-2bc2e09d55a4'
MARIA_BIRTH='2f015489-0d76-5a51-8d97-308aef4f26c2'
FEDOR_RECORD='3ec635e5-58b2-5b13-9ef5-0de9222b188b'
FEDOR_EVENTS={'birth':'56c97b7c-e019-539a-931d-3bf59d906224','baptism':'94e45fd4-91ec-5968-b28f-cc49656f4af3'}
KOZMA_PARTIAL='22d4a01d-6d28-5b35-8104-3e895c4d4249'
def museum_birth_record_id(volume,img,row):
 if volume=='2-23' and int(img)==16 and row=='left row 3':return FEDOR_RECORD
 if volume=='2-24' and int(img)==5 and row=='left row 6':return MARIA_RECORD
 return uid(f'museum-{volume}:{img}:{row}')
def migrate_partial_kozma(c):
 # The pilot row and the full transcription are the same original page/entry.
 # Preserve the old record and observations as an earlier transcription, but
 # not a second historical birth event or a second primary source.
 canonical=museum_birth_record_id('2-23',5,'right row 7')
 if not c.execute('SELECT 1 FROM record WHERE id=?',(KOZMA_PARTIAL,)).fetchone():return
 sql=c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='record_equivalence'").fetchone()[0]
 if 'earlier_transcription_of' not in sql:
  c.execute("ALTER TABLE record_equivalence RENAME TO old_record_equivalence")
  c.execute(sql.replace("'certified_copy_of','parallel_register_entry'","'certified_copy_of','parallel_register_entry','earlier_transcription_of'"))
  c.execute("INSERT INTO record_equivalence SELECT * FROM old_record_equivalence")
  c.execute("DROP TABLE old_record_equivalence")
 c.execute("UPDATE record SET record_type='earlier_transcription' WHERE id=?",(KOZMA_PARTIAL,))
 c.execute("INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)",(KOZMA_PARTIAL,canonical,'earlier_transcription_of','Same physical original register page and row, earlier partial pilot reading. Not another event or independent source.'))
 for (eid,) in c.execute('SELECT id FROM event WHERE source_record_id=?',(KOZMA_PARTIAL,)).fetchall():
  c.execute('DELETE FROM house_number_observation WHERE event_id=?',(eid,))
  c.execute('DELETE FROM event_participation WHERE event_id=?',(eid,))
  c.execute('DELETE FROM relationship_assertion WHERE event_id=?',(eid,))
  c.execute('DELETE FROM event WHERE id=?',(eid,))
# Unique births in the historical 1843–1851 copy; stable page/row IDs.
GAP955_IMAGES={4693:('1007310','9ea5fc87e9337649036ef6a9cfdce11d62714b57763a71362acd79bcd834950a',6,6),4692:('1007303','afe9522a0488180a4d30c39ebc4106c066f87b199ad8d43ec958d1aa49898cce',14,14),4691:('1007265','c78fadef5acc39ecc6750131165329c52be2868fe685cba43235d92bf41462fc',11,11),4690:('1007290','8634e4670c49072157864fc5d7435d1086d177e04328b22bb83314b5e644b9b2',14,14),4689:('1007354','0059778ec17b0a20df5c3cbefdf4eb0d676e4f7f49407a701eee6a5b8e5d19ad',7,7),4683:('1007364','d9d6dc7e175e4da1cd27753bd2f98fce56ae92eb57dfd272814d6a21b6e4dd07',5,5),4682:('1007370','c0ea48531d22aadfcee668b0c86ee637f04be94911b0d3f93e4bd1adca4a84a2',12,12),4681:('1007333','9f90894eb0f92a76b72ba4a93ea950ccea7bc57a7a8fc8516e35c86654b19427',12,12),4680:('1007306','6a36f698ba952fe9cb848225f102365ba1c4dc30d3eb8007f4e4ef3d8cc5fd3a',12,12),4679:('1007261','e6e87e3d76a92e5465cbf6f856fe6aed4689592f8fc8c0e5e43d5c654169356b',9,9),4678:('1007324','eee665dd31e9ae65971b44888da9d0025b45979b680133bcad638b75f641e2c5',10,10),4677:('1007316','fc933eac0852258202e76f2d89e5b46c848d67d1a2dd792c2a504cee2b584a87',5,5),4669:('1007362','4fd0690bee8644472b126a5b8653fd62c1dc78a57dbf8aad021966ee03167982',2,2),4668:('1007360','0f14e3c602276c412a1010766d2a5297715c919c09e70a5660568429d193fd71',8,8),4667:('1007351','1369951e833b5f0dc0bb4d96975fcfaf567aa6d9e8419a09fe536e0fc7366e88',10,10),4666:('1007340','415d7538d32599f87a208188b2777db43a6e9b8cf1b030d8eaa399a3c540cafb',10,10),4665:('1007357','64f6adb00670787a3cdfbffa2cf8ec51cfbf40022581461ff19c088f242a82fc',8,8),4664:('1007308','514fd257d8348401696961408ec9ab41ec601c8d0a0d82f78d9a59b1b8b467f6',10,10),4663:('1007365','83908e08bdf0ab8a504e5537f4d9eb210d4921cd6ac40e12cec976e3d4fcb902',9,9),4662:('1007276','60ccaf2e154475926bab93987afe07e2ec7d966e8cef473179fea614d340feb6',8,8),4661:('1007325','ee933740ef0f3e003a32ea44e1678754a6906b66025d05b1446ff1941229911f',9,9),4660:('1007368','5fb0a1c7fd510997fab00702339f3d9f0b093398468c724b965131b10e664aeb',4,4),4652:('1007343','c078b385d2330bfe14873db362604b0abe2f89ac2562d2d6382fa9ce8e58750c',4,4),4651:('1007341','a74dd34c56a0e6581ed662b5ea1cd128f88193184a7c9d32b30071aea0426212',9,9),4650:('1007363','29cd545e3276fa0272f16262399a2af48fda1ac400c6dad14ef7cab31860a810',7,7),4649:('1007282','1592d14bc2e62e3c774b185312dac879d5b7729caf90ccef430bd51c73207f45',7,7),4648:('1007288','c9375441edca317fd8adb1b0ab6f91e34127007ee1c0df790b5c2f934f22d0bc',4,4),4639:('1007337','b9b4a288d7ebf6f9e18717dfca4365a7d218e3f853dbeebc94d382b3966b36cc',6,6),4638:('1007283','b1d8195bc30dcc5c599754dbda7b4d14e312dc04bb442783dff163284412d3ac',11,11),4637:('1007275','2b91356f90681e2e03621b69dc4f561114b16c7fa223d06581fd4b4ce00633eb',13,13),4636:('1007259','af79b9531a30f4cedbe3c5e140ec3d780518e44813b072022411f7a1dcebc3e7',11,11),4635:('1007272','48f7a5dbe005908af472bdd0f22a8c09210176bc760a033fbbbebdffaf55597d',6,6),4630:('1007300','d74d2da3103c11cf6a1127dec5eb4294133885db83f736eb0b57c69a23c4fd0e',15,15),4631:('1007266','642fb1de31b866821793e48fd86d00dfe2554c45bdbceb88068dc4efe8c7b279',8,8),4629:('1007284','4fc799a051560a237c0b64417d41b6a5af2172c4e35f7dcb53a85365c32fe413',16,16),4627:('1007319','ebd36e2fead8b435e3225d949bf54ea9fea3102436f21514c20cef34843199de',7,7),4628:('1007321','11be6fde5fe5841bd90c9fa7c540ed76ecb16fe018678c99ad7c3f48992fd55f',14,14),4622:('1007258','fe198780deffab5251c4defec9ebe476d9d47793f6ed5a6f44263af244021afb',6,6),4621:('1007338','105dded498255b0c4053e9f584763d1ea9cf95b75b4bd8c809efd603b6a085a2',7,7),4620:('1007329','92dc2591f7d0b9e730bab45c9bab779842a214b3ede76ef28c859f425932b6d5',6,6),4619:('1007334','5f23fff62e56655f4f9fcf382f81c7ec57e97661ab3e53282a4c2b2e94bd0401',6,6),4618:('1007349','0d730ae639b755646330ce01f03e69130b42fd846f5522f367539b7f8531db78',6,6),4616:('1007355','d7cda33ade3e63efe5446007ba76e77cd86da4bdff12abfaaf287a73db69f1aa',6,6),4615:('1007293','76b1bae5f89f88e1c514061fe754f4e478f059200f25363acc900a3bb98995c0',3,3),4610:('1007352','16454e2a67421eab82fde6a10f00fb50dce2df8f00a40c5943bfe1c6f5d30c5a',1,1),4609:('1007278','968610f4ccfb5e5c7787dd06a6f04cb3ef10b0b54a099a1d879b70b94b039f57',6,6),4608:('1007328','683c9049200a636da43cb6fb6df148a7b0bea39ef51df35eb8bab18219383518',6,6),4607:('1007286','cc93a661bdd038167ec4228c0781cf2dd64d7d0d40b4779ef28fed98dac68244',6,6),4606:('1007305','90fc238f53082ea25cd6adba3ebf9ff425bf94dca7ee0ee92319986ab10d185b',6,6),4605:('1007350','aa42c99fd9fd2db84698c7985d71fbaf736ce78fa75f7505741f3f9d279ebf84',6,6),4604:('1007298','a9bbc363bf04dfe8023f4a6c354982f815394899b88955ab152a718b2bcd953a',6,6),4602:('1007289','2f2ab034f48fe3170d64e8b56774cb2bf0df8669141e9f91c7b0f865d52217bb',6,6),4600:('1007279','c0c40c4ad90b124c79c05c7641a82a5d89d50b84ecb3087439d9091df38f7eff',3,3),4601:('1007268','19f16f86f10058b906e94f90dd9ce834e59871be0db7ebbc4d4c8081dded4844',6,6),4593:('1007356','910d32e2edaf06b5655e522326965c73817d938c4fd609b0f9bcbc0926e18641',7,7),4592:('1007267','13912ccf711f567f128b2f166ef646ad70b95612ecbd823c28dc2488dcea5e34',9,9),4591:('1007315','d7ee9e5236ebeec861f661ae6cf2acce1d1ec130f38687f4209f1feabbbcbe74',9,9),4590:('1007367','4c4ee10dc45887a14e5427c8804e48ca07a8126482605b959fdb96d5bca74b5f',9,9),4589:('1007335','151665fb5504b16880c43cf123cafbdf58033bd98a52f1de3daa23e5228ee43a',10,10),4588:('1007369','e44fa81e82da57d662b54bcdd112b0bed04d3b34ee26c59ada9dad4898b03ee4',13,13),4587:('1007318','bfcb502e8df21f9b46ea8c4f9fbe1f2b6158a3b9565687a9f57d8fbfc27099b1',6,6)}
GAP955_URL='https://archium.tsdial.archives.gov.ua/file-viewer/138214'
GAP956_IMAGES={4701: ('1012614', '32dd12e2dc79030c27c17747b4431baf02d57c86b5548915b93768ec6a616742', 7, 7), 4702: ('1012593', '54b1b1d2edbcb801e9d488333174019cb5737842632b221495438f25245bbce7', 15, 15), 4703: ('1012587', 'f0a32a49edd0bf3b117e9bb1069937efcb5d848e8c9ac0a7df77908f10b0b3f9', 15, 15), 4704: ('1012617', '00c3354bbf0e5c656791325fa9b54954cc19a4620b78303714b0873d46b9ce1c', 18, 18), 4705: ('1012620', '261a0afa4d81227fad17be52be0e70c0c20e3f084a11c1740e116bed9d0def40', 6, 6)}
GAP956_IMAGES.update({4712: ('1012631', 'c00dec12da04d19df663d6a1748d11eb2395a9fa40caccc5d78684e0c930d2ba', 9, 9), 4714: ('1012600', '3f33aa5b76f92cb1749f1b69cfec2b411613612f4f419a8c68d0db80ab327417', 15, 15), 4715: ('1012629', '156b92261d6e1692b008760ccd37337a4289e22f344aee1e50c2d601a4bbbb4c', 15, 15), 4716: ('1012645', 'e747574d2f4d7d9fc6d93da5919bd29bccc0130ad870145852729227f8fe778d', 10, 10)})
GAP956_IMAGES.update({4723: ('1012626', '558f4004070c58b405697f45954d0cb4c1d2ea6d706d9f293a744e3ae6e49e6c', 8, 8), 4724: ('1012598', '824e9ae7485bc5b96103bd1b3f583955f655d98c1b6692a81f0215c6da3b0be9', 16, 16), 4725: ('1012588', '6249505848909a3a3baec29d5e79f92e67b19c47fc2ea607570342e153300050', 16, 16), 4726: ('1012590', 'a7528a457f21a6723e7ad4bf98a6cde410cd53ce5bb26af23be1d44adcffee8b', 18, 18), 4727: ('1012630', '88ccc8a8f17d6364b6c0b09d6e44bfa6add97dfd18f88d3a276af7965357c861', 10, 10)})
GAP956_IMAGES.update({4736: ('1012585', 'fe308df5e057ec43a3fa139b718d04e7709d8af5bb1602000f3b0f96e70975d2', 7, 7), 4737: ('1012639', '9dd7b8ce6826b5ed3da7baa9395dd80c4404c9ae1d3a240fb3c617bdc94c73f7', 17, 17), 4738: ('1012636', 'a401d429a41553dc140a1ac5aa1ddea9422d79559f870ee524559f9a13fa0468', 15, 15), 4739: ('1012632', '18cad65604b8e15c304c4bea316e157f24cfd59fdea0802bd0e91e95f5055827', 15, 15), 4740: ('1012624', '954f8128899011d10d8356c50cff0fd3979ea3409c3838cc9207a5ff5ec02616', 15, 15), 4741: ('1012634', '7c5e2e16eb67d50e49be4c853e5dc3edc20949ec0c17224054d62ac7b8df93bf', 1, 1)})
GAP956_IMAGES.update({4747: ('1012625', '9496a486dcf617312e4380d7684c456a32d6a9db180470b250e2ed8b288b5e1e', 7, 7), 4748: ('1012641', 'f2347d6dedacdb49d6dff245a59320c40209baf9014bc7cf3d26c8b6f784bf37', 16, 16), 4749: ('1012606', 'ecd85dccae5e999d9c16c74ffe69411c9668a8b11402fcb33847e71e8ee5d396', 16, 16), 4750: ('1012612', '27a7dcac18513a160f1163037d542d9c0a784eac3cdb322beda6b07bf1a3b423', 18, 18), 4752: ('1012642', 'ccf826b8e8b886376b7b934d67a49334f65526221612560d7be1ac307850eb4c', 4, 4)})
GAP956_URL='https://archium.tsdial.archives.gov.ua/file-viewer/138215'
ORIGINAL7709_IMAGES={3: ('1796140', '5c3086223d522ba75f0eb8fef8f93d948ef65dc303725296331f42059e42a11c', 12, 12), 4: ('1796046', 'c2f5dc591ef23e730a9a78ea8558e199f5115a3a081bfe8e48cc6f2561f14aca', 10, 10), 5: ('1796094', '87b73e4c6730126ce25097bb40650c2564591ef62e12ca402c013fd3b3be8f3c', 10, 10), 6: ('1796124', '8fe9913e1f9ae33d69d4cffcd4fb8f2dbd26296b18dda17dd08ef4d9414ef3e0', 11, 11), 7: ('1796161', '4d36d8a236ea01834af5311a11682338ebbb13ca68daf5c6f212c52d47c50764', 10, 10)}
ORIGINAL7709_IMAGES.update({8: ('1796114', '315c8f7a2bfc240272cb9112ca3dd30eccdd757e286330c8f2dee9e780133d8c', 10, 10), 9: ('1796028', '99a1dfaac3399d1dfd909aec6d37632d9f042f76a00f7b589bd9b8e523d619a3', 10, 10), 10: ('1796190', 'e9aaa7552e3353af83a3b77e7fe51f980d97bb980c73bb658af64430ea1fe4d7', 10, 10), 11: ('1796038', '7018047d912ae8267c06701d9a2e7947312098c4add2bf3300b9ec8f830dd1d9', 10, 10), 12: ('1796126', '16d205bb836b5230d3f71a16535b96c18370e0ad23e868b5b4d866ec7f2010dc', 10, 10), 13: ('1796151', '3a0f8262f00f71ae4ded393b230d818963149a23571e9a09f89d5f7f3799ff4e', 10, 10)})
ORIGINAL7709_IMAGES.update({14: ('1796091', '60749dbac24a1244a3fbe8f8af1a1f18d6b025b8959f3b225e4f27962c898c30', 10, 10), 15: ('1796213', 'f83bdea316b6ddd0b6b353b06274a67bcb457cea8ea28283401844f1fa0d2bba', 10, 10), 16: ('1796102', '74f1ae7d144a10ed8660ef8cdcffe0be818a49106c451c4729d66ded2eec0074', 10, 10), 17: ('1796119', '0710bfb6530b7be264d024d0430e5256568580889e4bc93cf297a5d0e433a29f', 10, 10), 18: ('1796188', 'd75f4355d18fef991b0e15adbee78f46e094387fbbd150e2c6d1ba8aba2f388a', 10, 10)})
ORIGINAL7709_IMAGES.update({19: ('1796206', '5332e8fb6b07822252a7b9c240db974d55849d45347788bf21fdc17726e29604', 11, 11), 20: ('1796204', '9507a858a58460b63623dd3878b0ec83d2eb76b9457e51a6b37f8aca263b9f9d', 10, 10), 21: ('1796189', '03f8cb28407f0b5a3f20584f0b3b02649e6c8fe1a6480555a4318e01244a6889', 10, 10), 22: ('1796111', '78a56f44d684f9df24676f1450e4defb72fc104bef885f1217f3097df0c05052', 10, 10)})
ORIGINAL7709_IMAGES.update({23: ('1796054', 'f940750b8867f5cf84aeeb08ae08fd6a43e9d5da8c66a7cbc0c1d22f8de5524f', 10, 10), 24: ('1796153', '0113d49b9c7d661a8723a868c786c94dd523ec12f9abdc433836d1f6e6195aca', 11, 11), 25: ('1796109', 'f269426055ded6ffaf61ac315982e845bef45ebe1a28ff4eb4a7798813699f85', 10, 10), 26: ('1796105', '6786b0b35b82106d045dd9f9d4062e17b51b2dc72a83d878b4c8c12d9600215c', 10, 10), 27: ('1796056', '62d21a8d43613249a12183b4e22d48fc9ebdce4d97fa25574933729a8689447b', 10, 10), 28: ('1796209', 'f3e5d4b66569e8301304b178184f8f148997246b9fea13a96e4c17bde4ab01a6', 11, 11), 29: ('1796128', '539a63e8d4b309fece7245a888bf099accd0ae9b9ede3fd6f2463eb1119c2a04', 10, 10), 30: ('1796142', '035f5ee858f02bfdfc8f8252401a295583d380aab4efb7549b363d9b968531e1', 10, 10)})
ORIGINAL7709_IMAGES.update({31: ('1796198', '07f16cbb38bca884d6f35e8c363e60655b16fde8fc23a9d0eedf09859599502d', 10, 10), 32: ('1796042', '94e3961aa30c80b75ebb0b113f179d70e8aff6dfabbb262afc4e65ddcd99926e', 10, 10), 33: ('1796200', 'c87a906f2338e0e873407961eb91c5645ad642973626cd2a99e33d35511493ec', 10, 10), 34: ('1796044', '5e2522738d82134ad927e720dfd5cfba6bb3ddc45fa08309c78cd00be1827282', 10, 10), 35: ('1796155', 'c073681a08e86589ac87b4e5661fc8da72f905c3e168a5ee7c1a9e376381cae1', 10, 10), 36: ('1796129', '129b3546eb2094238d968780b1e08bcce6c36278ec4fcff06c706405033a7008', 10, 10), 37: ('1796032', '5c17fcc486dc87f51cc18e9fc06e8402024798c9a79a4b1b2431be367106ca71', 10, 10), 38: ('1796092', 'd9d6d8a58c1dc99768a507114dae1dfe5e8638a4c2553bb87bffa61ac044b605', 10, 10), 39: ('1796026', 'f9829018f5b4bf28e1fe0025356d24f1c2d7c420ea269ee019980b53694b1b92', 10, 10)})
ORIGINAL7709_IMAGES.update({40: ('1796068', '82d214bee6a0cada8ec189e7556f0cdb2016dde85b4a6335bf0c1894623dc5fa', 10, 10), 41: ('1796084', 'fb578e775c70644b9aeaa59799e3c5ec208f60fc990544d956c40d7856c4b21d', 10, 10), 42: ('1796057', '171f9cb641ee39d4fb021ce18bf9566bb8830385855d52bef14826f0b9657ffd', 10, 10), 43: ('1796175', 'f4a5a2d0337c587a59afd2ef34c2440154fefd8ce7163bebd81ecebe025bfa13', 10, 10), 44: ('1796174', 'cf7a542a01d0a1498a89620543ae40eeb8a84486c17e78f23d456a989b0a3ef3', 10, 10), 45: ('1796065', 'b807419cfa5e2329949a132c5f596eed0ab4fe46fa17b9112f9db101d3e44ad3', 10, 10), 46: ('1796154', '1d1c56e4db848d9b27729f65adfad05b58718d7cf636b97b46587dda2ab421f2', 10, 10), 47: ('1796077', 'ead0af535eb5d2bb3276acbd0e72af96023fff70a83cf355e50896d56538ed79', 10, 10), 48: ('1796048', '9cdecbefa807bfc3113bc2183ea01f51a8c30c764d826fa61004a0b25a1be39a', 11, 11)})
ORIGINAL7709_IMAGES.update({49: ('1796211', 'e884a3fd0f4caaa04a98900ba6f2affcc5b099a5d8e65a0249b6a62a028b1262', 10, 10), 50: ('1796208', 'a4e16fa6099d94c5c5c7d229ea0dfd38f775f7bba0e41c2fdbf279089ea4e057', 11, 11), 51: ('1796139', '2dabe45384bd0a26a7364175d8b949e7b80be231751b58eb8ab1997f2d8a6c28', 10, 10), 52: ('1796127', '37fae7e4d3200e845d376a5e770289d5d0529ce3e2f0e17dc9941c4681069a56', 10, 10), 53: ('1796207', '3d92b57ebf2e4dbb42459b4aebad39ca5ce5c27ba48d1dd0b628122598b22b2f', 10, 10), 54: ('1796181', '636764590857eab40b360433a2d2fb861b66c2f29d1516e5be9aa72a11312db0', 10, 10), 55: ('1796069', '5b3878ea2f725309005c6d5e34a9e4e8426031963744b25111b479d45f9f5eda', 10, 10), 56: ('1796088', 'e2d832d0e7018a58a976d717e3fc0f73a951a52578ea352bf129b4cf44536041', 10, 10)})
ORIGINAL7709_IMAGES.update({57: ('1796093', '49812bb8d485d45583fa548fc8348634d5f0d0744372bd452f04cb881c4006e2', 10, 10), 58: ('1796083', '5b110b73939ab15fbfaa30ad7c1cf004a47c775d51cce4869f22952e39d48abd', 11, 11), 59: ('1796036', '5af18f263dcf61d694793c94445d8a298f2c77b805f589185fa09fc62e56a362', 10, 10), 60: ('1796118', '35d81c6221694fa8122300f53920d29806634f5a4c2a033b9b9a720627749624', 10, 10), 61: ('1796061', 'a80d80831640bc299a6070c3f307a2570e8dc1a2b2f15f72e7eeb7505684dedf', 10, 10), 62: ('1796216', 'ff697103733257113a3a09972f647b3807d28522e67dbca007d9d11b20ec66c6', 10, 10), 63: ('1796141', '17b97740a84e89263f38e0eda06f0a6e76ad165ff4b432eb36c63b91c6a8848c', 10, 10), 64: ('1796184', '488e0c88a715dd887a497f89f3d3e44e03fdfe60e5d3f16ef1af55b478106f71', 11, 11)})
ORIGINAL7709_IMAGES.update({65: ('1796071', '2a32d224ff368b85042d6c5329b5b778b9c736b0e35eda3a2829ec86ad92d348', 10, 10), 66: ('1796086', '54fbec63cb6fac2ed6b7a8623bea30695ae7614e9bd676408645b152005b562b', 10, 10), 67: ('1796214', 'ff3e28a31798413d8d8ffcebc8ceb5e2e1a28f50e85ed7529b5df9e666338e39', 11, 11), 68: ('1796183', '2b0cae40d85c0c832619dfe81bc140d64065369cdf5a50d0387dd57260c4898d', 10, 10), 69: ('1796082', 'fd91ac055a452b7b41f400ebd0e1bc07245cb4ef21a359526a72bb52d4e9c87b', 10, 10), 70: ('1796164', '7f1b490f7915b3a1696879b0290702c314c10b763ae6f0c2e7f275a508290ef7', 10, 10), 71: ('1796147', 'c3b7fbd9570a50bd79f4bc60365db26f661eebd93d31e9d48c805260e2e39ae3', 10, 10), 72: ('1796059', 'd2636ae76e14b37e799f779e9648e2e0fca897df7fc1e7b9534e0e94e84addbf', 10, 10), 73: ('1796137', 'c9d7ba067046266f1a1f41793710a86b2b02681f034e3514262dbd2e2630a32b', 10, 10), 74: ('1796168', 'cb05be4d47e9b9ed17004e814b7b9e40dcc72f724bf11ff73e980679a4671293', 10, 10), 75: ('1796096', '25a12b51ea454efc736b45423089305efe27cda67f8450019f0d25f3e0180c5b', 10, 10), 76: ('1796158', '580eff051c76afe11615585ff3b5f0c0c24162c13ceb69db68c43a6acecf9e50', 10, 10)})
ORIGINAL7709_IMAGES.update({77: ('1796125', 'e9526992d1a851a17d1618d41619c7effebd7ce59186ee6e1955ce5d798c1502', 10, 10), 78: ('1796040', '06e48674acf2ef3910e07d89e23ae0039a9904cde240ec5247933560ebd1eb81', 9, 9), 79: ('1796221', 'f726f86e7a4c465af81115578fe7d177754a7fe34e10438f6bae1797440637e4', 10, 10), 80: ('1796099', '0ccd5102472ef10665d8f48fdaaaa0fb5b71a468e23412ff77be6401e259ac2c', 10, 10), 81: ('1796085', 'f584a67dc6fce14aa409b75cbaa2cfa48a9ec060d98be839100bb5891be8a7a7', 9, 9), 82: ('1796101', '3c8619bafb423e771567022911f5d44beeb67a07b6fa4a1c6e7a5c1e28cbecd2', 10, 10), 83: ('1796121', '7f41693beb68a3d5f12fc8d9e207fb8f9fdc24f5169b88e8247c82f80290883f', 10, 10), 84: ('1796199', 'db2a4a183737d688bb43433948ffecda18349915f1065a586953fdf483bbd2c7', 10, 10), 85: ('1796192', 'fd3d29ac9d21eb0058e632391ad5edd1ed0c86503fcf8d95942e323e05ff7a7c', 7, 7), 86: ('1796080', 'f25d4f749ece7aa82b6e882ca160377be80544814d1c71fcb3437bf38b85e991', 3, 3), 87: ('1796149', 'e45821bc0599e8796916f128f277f112377e27d26aa9d7a27753bf2740c9874e', 10, 10), 88: ('1796025', 'c87c3972e36258838a2efe995fe1b33f118a4493c30328b18520824dbb2fb4ec', 10, 10)})
ORIGINAL7709_IMAGES.update({89: ('1796047', 'f979241c0f0f697ff019144440b730c1562fd2673aec58f552611b1e9d7d8606', 10, 10), 90: ('1796116', '6e279ccc4b149eee0e5c7343af3ab1f0c692748b3bb0f340c9ff7809d2bcafe6', 10, 10), 91: ('1796122', 'dc7267b2f61b34748f877ba01b585007db15cd3c1835d31a400cae7f7899c460', 10, 10), 92: ('1796075', 'a7060fc1b07ff1e89321d36c16944f6ad175768d9dc46b961870ddf49567c5c3', 10, 10), 93: ('1796103', 'af71ee438695710e2a203c2b0c7ef581dcd6bde777074fe9bb331305955fba20', 10, 10), 94: ('1796050', 'fe4a3050693795c9635693d89e33f3d849dd8b5ee8569a98d8a0762c3fe2e090', 11, 11), 95: ('1796034', 'e5f7da9ba2918222583679dc832bd12aec95ab3a996aeab924c61d89ee624cf8', 9, 9), 96: ('1796171', 'efea5ef1888f9533c7fd054a772b01218547dd18ff7030b4a48ca03a3b0ef104', 10, 10), 97: ('1796076', '0a611bdc5ea8c3f389107078035a5934f1160ae1f9bd26491f2dae3942d81db9', 10, 10), 98: ('1796072', 'b7b2e0b3dd1c84adccbf43a4d06cc09fae856829f1cd36be93c30613d451f435', 10, 10), 99: ('1796123', '6219e5007f741a43fdbd9aa7eb06dac8a604a37f6c9ad4da90f4ad272abc95df', 10, 10), 100: ('1796108', '4f1141077e982fd9391d09cabc03092d8386dabd2ef6bcc02ddce64e17364ddb', 10, 10)})
ORIGINAL7709_IMAGES.update({101: ('1796210', '0b71f38b815d58b4ce55cf04480e551fa9a44205918e4a8c8f859b1b7e7a8ae4', 10, 10), 102: ('1796177', '8d464f5cb3db151e55776727b2f15836cac7cb8142f02e8e5f6ed7bb30e3432b', 10, 10), 103: ('1796041', '7875b49192a57578bf1e063177880c4d83878c28db9a08858164a66718e348ae', 10, 10), 104: ('1796217', '279763ca458dac4af2c9b36fb4cf6ed8e06ecb31a95e08ff1f96d6bf59b23de8', 9, 9)})
ORIGINAL7709_URL='https://archium.tsdial.archives.gov.ua/file-viewer/144982'
def ingest(c,path,img,museum=False,gap954=False,gap955=False,gap956=False,original7709=False):
 volume3=museum=='2-23'
 volume4=museum=='2-24'
 museum_prefix='museum-2-24' if volume4 else 'museum-2-23' if volume3 else 'museum-2-22'
 museum_url=MUSEUM24_URL if volume4 else MUSEUM23_URL if volume3 else MUSEUM_URL
 if original7709:fileid,sha,expected,total=ORIGINAL7709_IMAGES[img]
 elif gap956:fileid,sha,expected,total=GAP956_IMAGES[img]
 elif gap955:fileid,sha,expected,total=GAP955_IMAGES[img]
 elif gap954:fileid,sha,expected,total=GAP954_IMAGES[img]
 else:fileid,sha,expected=(MUSEUM24_PAGES if volume4 else MUSEUM23_PAGES if volume3 else MUSEUM_PAGES if museum else IMAGES)[img];total=17 if img==4454 and not museum else expected
 pg=uid('page:'+str(img));sid=uid('source' if img<=4323 else 'source:1791-1800' if img<4365 else 'source:1803-register');link=URL+'#file-'+fileid
 ref,title=(REF,TITLE) if img<=4323 else ('TsDIAL 201/4a/953 — Voloshcha births 1791–1800','Extractus ex libris metricalibus natorum ab anno 1791 ad 1800 inclusive, Woloszcza Greek Catholic parish')
 if img>=4365:ref,title=('TsDIAL 201/4a/953 — Voloshcha births beginning 1803','Voloshcha Greek Catholic parish, natorum register beginning February 1803')
 if museum:
  pg=uid(museum_prefix+':page:'+str(img));sid=uid(museum_prefix+':source');link=museum_url+'#page='+str(img)
  ref,title=(MUSEUM24_REF,MUSEUM24_TITLE) if volume4 else (MUSEUM23_REF,MUSEUM23_TITLE) if volume3 else (MUSEUM_REF,MUSEUM_TITLE)
 if gap954:
  pg=parallel_uid('page:'+str(img));sid=parallel_uid('source:954:1831-1835');link='https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-'+fileid
  ref='TsDIAL 201/4a/954 — Voloshcha births 1831–1835 parallel register';title='Extractus ex libris metricalibus natorum parochiae rit. gr. Woloszczensis, 1831–1835'
  if img>=4541:
   sid=parallel_uid('source:954:1840')
   ref='TsDIAL 201/4a/954 — Voloshcha births 1840 parallel register';title='Copia Libri Metrices Natorum Parochiae gr. cath. Woloszczynensis Ecclesiae ad S. Joannem Baptistam, 1840'
  if img>=4562:
   sid=parallel_uid('source:954:1841-1842')
   ref='TsDIAL 201/4a/954 — Voloshcha births 1841–1842 parallel register';title='Copia Libri Metrices Natorum Parochiae Woloszcza ex anno 1841 et 1842'
 if gap955:
  pg=uid('955:page:'+str(img));sid=uid('955:source:births');link=GAP955_URL+'#file-'+fileid
  ref='TsDIAL 201/4a/955 — Voloshcha births 1843–1851';title='Copia Metrices Natorum, Voloshcha Greek Catholic parish'
 if gap956:
  pg=uid('956:page:'+str(img));sid=uid('956:source:births');link=GAP956_URL+'#file-'+fileid
  ref='TsDIAL 201/4a/956 — Voloshcha births 1888–1899';title='Liber natorum, Voloshcha Greek Catholic parish, certified copies'
 if original7709:
  pg=uid('7709:page:'+str(img));sid=uid('7709:source:births');link=ORIGINAL7709_URL+'#file-'+fileid
  ref='TsDIAL 201/4a/7709 — Voloshcha original births';title='Метрика рожденныхъ / Liber natorum, Voloshcha Greek Catholic parish, original register'
 rows=list(csv.DictReader(path.open(),delimiter='\t'))
 assert len(rows)==expected and len({r['row'] for r in rows})==expected
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,museum_url if museum else 'https://archium.tsdial.archives.gov.ua/file-viewer/138213' if gap954 else GAP956_URL if gap956 else GAP955_URL if gap955 else ORIGINAL7709_URL if original7709 else URL,None,'original' if original7709 else 'certified_copy' if gap955 or gap956 else 'original' if museum or img>=4365 else 'certified_copy','Latn','Original parish register, link only; no scans hosted.' if original7709 else 'Historical parish copy; primary source of these uniquely surviving entries. No source scans hosted.' if gap955 or gap956 else 'Link only; archival parish register; no certification asserted.' if museum or img>=4365 else 'Link only; historical copy, not independent evidence of original event.'))
 note='All visible birth entries indexed; original Latin/Polish spelling retained; 1837 certification concludes image 4323.' if img<=4323 else 'All visible birth entries indexed; 1791–1800 birth series title image 4327; explicit village heading preserved; original certification concludes image 4338 (10 December 1837).'
 if img>=4365:note='Visible birth entries transcribed; dates and unclear marks retained. Register begins February 1803, not a complete series for 1801–1802.'
 if img==4454 and not museum:note='Six newly recovered births and eleven matching parallel entries; all 17 rows preserved.'
 if gap954:note='Mixed evidence: 14 births in surviving archival extract fill missing original July–October 1834 leaves, plus one November entry matched to surviving original. No duplicate events.'
 if gap954 and img>=4541:note='Mixed evidence: six November 1840 births absent from surviving original leaves are indexed from the parallel copy; remaining rows match original births. No duplicate events.'
 if gap954 and img>=4562:note='Surviving archival parallel register after original volume IV ends 29 March 1842; later entries indexed directly. No duplicate events.'
 if gap955:note='Historical copy of the Greek Catholic birth register. All visible birth entries transcribed, each distinct dated birth and baptism; exact names, condition and pedigrees retained. Printed page 1 starts January 1843.' if img==4587 else f'Historical copy, {"January–March" if img==4588 else "March–May" if img==4589 else "May–June" if img==4590 else "June–August"} 1843; {expected} visible birth rows, separate baptism dates, explicit pedigrees, named godparents and role qualifications. Footer names Michael Janowski as Voloshcha parish priest; no row-level officiant assumption.'
 if gap955 and img>=4600:note=f'{1848 if img>=4648 else 1847 if img>=4635 else 1846 if img>=4627 else 1845 if img>=4615 else 1844} historical birth register copy; {expected} visible rows; named grandmothers’ parents preserved as separate sourced relationships where stated.'
 if gap955 and 4660<=img<=4669:note=f'1849 certified birth register; {expected} entries. Serial column denotes annual sequence, not house number; later replacement forms explicitly record house numbers. Source-locality statements and exact parentage preserved.'
 if gap955 and 4677<=img<=4683:note=f'1850 certified birth register; {expected} named births, printed Serialis struck through and replaced by Domus (house). Source-locality and multigeneration parentage preserved.'
 if gap955 and img>=4689:note=f'1851 certified birth register, {expected} entries; printed distinct Numerus serialis and Numerus Domus columns, both transcribed. Exact parentage and locality statements preserved.'
 if gap955 and img==4692:note+=' Two illegitimate twins carry separate annual serials and an explicit signed paternal acknowledgment.'
 if gap955 and img==4682:note+=' Eleven physical entries include one pair of twins, represented as separate people with shared row and separate sponsors.'
 if gap955 and img>=4660:note=f'1849 certified birth register; {expected} entries. Serial column denotes annual sequence, not house number; later replacement forms explicitly record house numbers. Source-locality statements and exact parentage preserved.'
 if gap956 and 4747<=img<=4752:note=f'1899 certified register of Voloshcha births; {expected} visible children, annual serial and house distinct; duplicate refilm 4751 excluded.'
 elif gap956 and 4736<=img<=4741:note=f'1896 certified register of Voloshcha births; {expected} visible children, twin serials 9 and 54. House numbers distinct from serials, adjacent Mainych excluded.'
 elif gap956 and 4723<=img<=4727:note=f'1891 certified register of Voloshcha births; {expected} visible children. Annual serial separate from house; adjacent Mainych excluded. No independent baptism date where absent.'
 elif gap956 and 4712<=img<=4716:note=f'1889 certified register of Voloshcha births; {expected} visible children. Annual serial separate from house; two children share twin serial 4. Image4713 is duplicate refilm, not indexed. Adjacent Mainych excluded.'
 elif gap956:note=f'1888 certified register of Voloshcha births; {expected} visible entries for Voloshcha. Explicit village heading and annual serial numbers distinct from house numbers. On image4705 the adjacent Mainych births are outside village scope.'
 if original7709:note=f'Original parish birth register, printed pages {2*(img-1)-(2 if img>=86 else 0)}–{2*(img-1)+1-(2 if img>=86 else 0)}; {expected} visible children. One date recorded unless a second date explicitly written. Annual serial is distinct from house number.'
 if original7709 and img==98:note+=' Nine numbered children and a separate unnumbered Cyrillic interlinear notice; no serial or house inferred.'
 if museum:note='Original birth register, distinct birth and baptism date columns; exact dates and parents’ condition retained.' if volume3 or volume4 else 'Original birth register; printed instructions specify birth date only. Baptism date not separately documented; retained as undated event with named godparents.'
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'PDF page {img}' if museum else f'Image {img}',link,sha,'transcribed',total,note))
 if img>=4328 or original7709:c.execute('UPDATE page SET notes=? WHERE id=?',(note,pg))
 if original7709 and img==98:c.execute('UPDATE page SET expected_rows=? WHERE id=?',(total,pg))
 if volume4 and img==16:c.execute('UPDATE page SET notes=? WHERE id=?',('Explicit multi-generation parentage; left physical row5 is struck out as duplicate of Feodorus h46 February25, no extra birth. Right first row amended date/house; original literal and comparison retained.',pg))
 for r in rows:
  rid=museum_birth_record_id('2-24' if volume4 else '2-23' if volume3 else '2-22',img,r['row']) if museum else parallel_uid(f'{img}:{r["row"]}') if gap954 else uid(f'955:{img}:{r["row"]}') if gap955 else uid(f'956:{img}:{r["row"]}') if gap956 else uid(f'7709:{img}:{r["row"]}') if original7709 else uid(f'{img}:{r["row"]}')
  if original7709 and r['birth_normalized'][:4] in ('1896','1899'):
   original_birth_comparisons.compare(c,r,img,pg,rid,link,uid,person_name,original_birth_comparisons.load_mapping())
   continue
  fedor=rid==FEDOR_RECORD; maria=rid==MARIA_RECORD
  events=FEDOR_EVENTS if fedor else {'birth':MARIA_BIRTH,'baptism':uid(rid+':baptism')} if maria else {k:uid(rid+':'+k) for k in ('birth','baptism')}
  cyrl_notice=original7709 and img==98 and r['row']=='right interlinear notice below row 3'
  source_script='Cyrl' if cyrl_notice else 'Latn'
  stillborn=r.get('birth_outcome')=='stillborn'
  if stillborn:
   assert not r['baptism_literal'] and not r['baptism_normalized'] and not r['sponsor_1'] and not r['sponsor_2'] and not r.get('baptizing_priest')
   events.pop('baptism')
  notes=r['notes'] or None
  transcript=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in ('birth_literal','baptism_literal','house','child','sex','religion','legitimacy','father','mother','parents_condition','sponsor_1','sponsor_2','sponsor_condition','locality_literal'))
  for field in ('paternal_grandfather','paternal_grandmother','maternal_grandfather','maternal_grandmother','paternal_grandmother_father','paternal_grandmother_mother','maternal_grandmother_father','maternal_grandmother_mother'):
   if r.get(field):transcript+=' | '+field+': '+r[field]
  if cyrl_notice:transcript+=' | original interlinear text: '+r['notes']
  if r.get('paternity_note') and not cyrl_notice:transcript+=' | paternal_acknowledgement: '+r['paternity_note']
  if r.get('serial_number'):transcript+=' | numerus_serialis: '+r['serial_number']+' (annual entry number; not house)'
  if not gap956 and not original7709 and r.get('serial_number'):transcript+=' | numerus_serialis: '+r['serial_number']+' (annual entry number; not house)'
  if stillborn:transcript+=' | birth_outcome: stillborn (explicit source wording: '+r['child']+')' if original7709 or gap956 and img>=4747 else ' | birth_outcome: stillborn (explicit todgeboren)'
  if r.get('midwife'):transcript+=' | midwife_name: '+r['midwife']+' | midwife_role_evidence: '+r['midwife_role_evidence']
  if r.get('baptizing_priest'):transcript+=' | baptizing_priest: '+r['baptizing_priest']
  if r.get('midwife_approval_as_written'):transcript+=' | midwife_approval_as_written: '+r['midwife_approval_as_written']
  conf='qualified' if notes or '[' in transcript.replace('[blank]','') else 'clear'
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'stillbirth' if stillborn else 'birth_and_baptism',transcript,source_script,conf,notes))
  if original7709 and img==98 and r['row']=='right row 3':c.execute('UPDATE record SET exact_transcription=?,notes=?,confidence=? WHERE id=?',(transcript,notes,conf,rid))
  if original7709 and stillborn: c.execute('UPDATE record SET exact_transcription=? WHERE id=?',(transcript,rid))
  if fedor or maria:
   # Upgrade selected pilot transcription in place while retaining public record,
   # event, observation and person UUIDs. Correct sponsor roles to baptism only.
   c.execute("UPDATE record SET page_id=?,row_locator=?,record_type='birth_and_baptism',exact_transcription=?,confidence=?,notes=? WHERE id=?",(pg,r['row'],transcript,conf,notes,rid))
   c.execute("DELETE FROM relationship_assertion WHERE record_id=?",(rid,))
   c.execute("DELETE FROM event_participation WHERE event_id=? AND role IN ('godfather','godmother')",(events['birth'],))
   c.execute("DELETE FROM house_number_observation WHERE event_id=?",(events['baptism'],))
   c.execute("UPDATE event SET house_number_original=NULL WHERE id=?",(events['baptism'],))
  corrected=not museum and (img,r['row']) in CORRECTED_ROWS
  if corrected:c.execute('UPDATE record SET exact_transcription=?,confidence=?,notes=? WHERE id=?',(transcript,conf,notes,rid))
  house=r['house'] or None
  for k,eid in events.items():
   d=r[k+'_normalized'] or None;lit=r[k+'_literal'] or None
   # Parish heading, not necessarily exact village; names may say ex Mainicz.
   c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,k,lit,d,precision(d) if d else 'unknown','Gregorian (assumed)' if d else None,r['locality_literal'],('Mainych' if r['locality_literal']=='de Maynicz (explicit child locality)' else 'Voloshcha' if gap956 or original7709 or r['locality_literal'].startswith('Ex Villa Woloszcza') else 'Voloshcha parish (individual village not established)'),house if (not museum and not gap954 and not gap955 and not gap956 and not original7709) or k=='birth' else None,rid))
   if fedor or maria:c.execute('UPDATE event SET date_original=?,date_normalized=?,date_precision=? WHERE id=?',(lit,d,precision(d),eid))
  if img>=4365:
   # The 955 birth register explicitly writes Mainych in the child's house column on some entries.
   # Do not mistake the parents' place of residence for the child's locality.
   norm='Voloshcha' if gap956 else 'Mainych' if gap955 and r['locality_literal']=='de Maynicz (explicit child locality)' else 'Voloshcha parish (individual village not established)'
   c.execute("UPDATE event SET locality_normalized=? WHERE source_record_id=?",(norm,rid))
  for k,val in r.items():
   if k in {'image','row','notes','birth_normalized','baptism_normalized'}:continue
   normalized={'birth_literal':r['birth_normalized'],'baptism_literal':r['baptism_normalized'],'sex':{'M':'male','F':'female'}.get(r['sex'])}.get(k)
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,val or None,normalized,'blank' if not val else 'qualified' if '[' in val or (k in ('birth_literal','baptism_literal') and len(normalized or '')<10) else 'clear',None))
   if original7709 and img==98 and r['row']=='right row 3' and k in ('parents_condition','sponsor_condition'):c.execute('UPDATE record_field SET value_as_written=?,verification=? WHERE record_id=? AND field_key=?',(val,'clear',rid,k))
   if corrected and k=='mother':
    c.execute("UPDATE record_field SET value_as_written=?,verification=? WHERE record_id=? AND field_key='mother'",(val,'qualified',rid))
  original_pids={}
  def add(role,key,raw,eventtypes,surname=None,refnote=None):
   if not raw:return None
   if gap955 and img>=4660 and re.match(r'^(?:matris?|patris?|patre) ignot',raw,re.I):return None
   pid=uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
   if fedor or maria:
    prior=c.execute("SELECT id,person_id FROM observation WHERE source_record_id=? AND role=?",(rid,role)).fetchone()
    if fedor:assert prior,(rid,role)
    if prior:oid,pid=prior
   c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-28T00:00:00Z','provisional'))
   # Never overwrite previously reconciled observation pointers on reingestion.
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,source_script,None,refnote))
   if (corrected and role=='mother') or maria:
    c.execute('UPDATE observation SET name_as_written=? WHERE id=?',(raw,oid))
   actual,existing_role=c.execute('SELECT person_id,role FROM observation WHERE id=?',(oid,)).fetchone()
   # A newly recognized given-name form can refine generic sponsor to a
   # sex-specific role without creating a second observation or UUID.
   if existing_role=='sponsor' and role in ('godfather','godmother'):
    c.execute('UPDATE observation SET role=? WHERE id=?',(role,oid))
    c.execute("DELETE FROM event_participation WHERE observation_id=? AND role='sponsor'",(oid,))
   else:role=existing_role
   original_pids[actual]=pid
   for k in eventtypes:c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(events[k],oid,role))
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'as_written'),actual,oid,raw,source_script,None,'as_written','observed',None))
   if corrected and role=='mother':
    c.execute("UPDATE name_form SET name=? WHERE id=?",(raw,uid(oid+'as_written')))
   # A single source may explicitly name a surname alternative (vel, vulgo)
   # or a child's alternate given name. Preserve the one observation/UUID,
   # literal phrase, and separately searchable alternate form.
   alt=re.fullmatch(r"([A-Za-zÀ-ž]+) ([A-Za-zÀ-ž]+) (?:vel|vulgo|recte) ([A-Za-zÀ-ž]+)",raw,re.I)
   given_alt=re.fullmatch(r"([A-Za-zÀ-ž]+) vel ([A-Za-zÀ-ž]+)",raw,re.I) if role=='child' else None
   normalized=None if stillborn and role=='child' else person_name(raw,surname)
   if cyrl_notice:normalized={'child':('Марко Нечипор','Marko Nechypor'),'father':('Василь Нечипор','Vasyl Nechypor'),'mother':('Катерина','Kateryna')}.get(role)
   if (gap956 or original7709) and role.endswith('_reference'):
    genitives={'pantelimonis':'Pantelemon','herasimi':'Harasimus','harasimi':'Harasimus','joachimi':'Joachimus','justini':'Justinus','isidori':'Isidorus','cyrilli':'Cyrillus','constantini':'Constantinus','eustachii':'Eustachius','bartholomei':'Bartholomeus','alexii':'Alexius','theodosiae':'Theodosia','feuroniae':'Feuronia','justinae':'Justina','irinae':'Irina','helenae':'Helena','helene':'Helena','parasceviae':'Parascevia'}
    if original7709:genitives.update({'benedicti':'Benedictus','panteleimonis':'Pantelemon','pantaleimonis':'Pantelemon','blasii':'Blasius','mathiae':'Mathias','gregorii':'Gregorius','michaelis':'Michael','joannis':'Joannes','nicolai':'Nicolaus','pakhomii':'Pakhomius'})
    form=genitives.get(raw.split()[0].casefold().rstrip('.,:'))
    if form:normalized=person_name(form,surname) or normalized

   # Latin genitives in explicitly extracted grandparent phrases are not
   # new given names. Scope these readings to named ancestral references.
   if not normalized and role in ('paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'):
    given_genitives={'mariae':'Maria','annae':'Anna','anastasiae':'Anastasia','barbarae':'Barbara','febroniae':'Feuronia','romani':'Romanus','valentini':'Valentinus','jacobi':'Jacobus','alexii':'Alexius','theodori':'Theodorus','pauli':'Paulus','simeonis':'Simeon'}
    form=given_genitives.get(raw.split()[0].casefold().strip('.,:'))
    if form:normalized=person_name(form,surname)

   alias_forms=[]
   if alt:
    first,_,other=alt.groups()
    alias_forms.append((first+' '+other,'Latn',None))
    alias_normalized=person_name(first,other)
    if alias_normalized:alias_forms.extend([(alias_normalized[0],'Cyrl','uk'),(alias_normalized[1],'Latn','uk')])
   if given_alt:
    first,other=given_alt.groups()
    alias_forms.append((other,'Latn',None))
    alias_normalized=person_name(other,surname)
    if alias_normalized:
     alias_forms.extend([(alias_normalized[0],'Cyrl','uk'),(alias_normalized[1],'Latn','uk')])
     if not normalized:normalized=alias_normalized
   for val,script,language in sorted(set(alias_forms),key=lambda x:(x[0],x[1],x[2] or '')):
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'explicit-alt:'+script+':'+val),actual,oid,val,script,language,'other_alias','proposed','Explicit alternative in source; normalized version may infer child surname from recorded father. Full literal wording retained.'))
   if normalized:
    for value,script,kind in [(normalized[0],'Cyrl','canonical_ukrainian'),(normalized[1],'Latn','latin_alias')]:
     c.execute('INSERT INTO name_form VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,notes=excluded.notes',(uid(oid+kind),actual,oid,value,script,'uk',kind,'proposed','Proposed normalized or transliterated name; child surname inferred from explicitly named father; maiden name not established merely by surname form. Original phrase retained.'))
   return actual
  def rel(a,verb,b,k,extra=None,status='observed'):
   if a and b and a!=b:
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+verb+':'+original_pids[a]+':'+original_pids[b]),a,verb,b,events[k],rid,status,extra))
  explicit_pedigree='paternal_grandfather' in r
  dad_of_dad=(r.get('paternal_grandfather') or None) if explicit_pedigree else referenced_name(r['father'],'father') if re.search(r'\bfilius\b',r['father'],re.I) else None
  def grand_surname(raw):
   if not raw:return None
   parts=raw.split()
   if (gap956 or original7709) and len(parts)>=4 and parts[1].casefold()=='de' and parts[2].casefold()=='progenie':return parts[3] if raw_surname(parts[3]) else None
   if len(parts)>=3 and parts[1].casefold() in {'a','ex','de','z'} and raw_surname(parts[2]):return parts[2]
   return surname_token(raw)

  f_surname=(surname_token(r['father']) or grand_surname(dad_of_dad)) if explicit_pedigree else surname_token(dad_of_dad or r['father'])
  if (gap956 or original7709) and not r['father'] and re.match(r'^\S+ \S+ filia',r['mother'],re.I):
   f_surname=surname_token(r['mother']) # Explicit maternal surname used as normalized search form, not a paternal assertion.
  child=add('child','child',r['child'] or '[name not recorded]',events,f_surname, None if r['child'] else 'The child name cell is blank; editorial placeholder, not a literal name.')
  dad=add('father','father',r['father'],events,f_surname,'Named father in interlinear legitimation notice; no dated acknowledgment asserted.' if cyrl_notice else 'Explicit acknowledgment in the source note. '+r['paternity_note'] if r.get('paternity_note') else None)
  dad_of_mom=(r.get('maternal_grandfather') or None) if explicit_pedigree else referenced_name(r['mother'],'father')
  m_surname=(grand_surname(dad_of_mom) if explicit_pedigree else surname_token(dad_of_mom or '')) # only documented paternal name, not husband's
  if not dad_of_mom and len(r['mother'].split())==2: m_surname=surname_token(r['mother']) # explicit recorded surname form, maiden status unestablished
  if museum and not m_surname:
   parts=r['mother'].split()
   if len(parts)>=3 and parts[1].casefold() in {'a','ex','de','z'} and raw_surname(parts[-1]):m_surname=parts[-1]
  mom=add('mother','mother',r['mother'],events,m_surname)
  rel(dad,'father_of',child,'birth',r.get('paternity_note') or None);rel(mom,'mother_of',child,'birth')
  if (original7709 or gap956 and img>=4712 or gap955 and img>=4660) and mom and (widow:=re.search(r'\bvidua post (?:p\.d\. )?([^ ]+ [^ ]+)' if gap956 or original7709 else r'\bvidua post ([^ ]+ [^ ]+)',r['mother'],re.I)):
   previous=add('mother_former_spouse_reference','mother-former-spouse',widow.group(1),['birth'],surname_token(widow.group(1)),'Named deceased spouse, not identified as father of child.')
   rel(previous,'former_spouse_of',mom,'birth','Source explicitly describes mother as widow of this man; no paternity inferred.')
  if r.get('midwife'):
   explicit=r['midwife_role_evidence']=='explicit'
   role='midwife' if explicit else 'possible_midwife'
   explanation='Obstetrix explicitly identifies the named woman.' if explicit else 'The additional name appears in the same register position as explicitly labelled midwives; occupational role inferred, not explicitly stated in this entry.'
   if r.get('midwife_approval_as_written'):explanation+=' Source marks approval status as '+r['midwife_approval_as_written']+' (not approved); historical annotation, not a modern determination.'
   attendant=add(role,'midwife',r['midwife'],['birth'],surname_token(r['midwife']),explanation)
   rel(attendant,'midwife_of' if explicit else 'possible_midwife_of',child,'birth',explanation,'observed' if explicit else 'hypothesis')
  if r.get('baptizing_priest'):
   officiant=add('baptizing_priest','baptizing-priest',r['baptizing_priest'],['baptism'],surname_token(r['baptizing_priest']),'Explicit Baptizavit marginal note.')
   rel(officiant,'baptized_child',child,'baptism','Explicit Baptizavit marginal note; named officiant, not a parent or sponsor.')
  if volume3 and img==15 and r['row']=='left row 3':
   priest=add('baptizing_priest','baptizing-priest','Antonius Kotowicz',['baptism'],'Kotowicz','Margin names Baptizans Antonius Kotowicz, dean of Mokrzany; recorded officiant.')
   rel(priest,'baptized_child',child,'baptism','Named officiant in marginal note; corroborated by parallel register.')
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'baptizing_priest','Antonius Kotowicz',None,'qualified','Marginal note and parallel register identify the officiant as dean of Mokrzany.'))
  if volume3 and img==11 and r['row']=='left row 5':
   # Source's Polish marginal note names a presumed father who acknowledged
   # the child. Record the qualified claim separately from ordinary parentage.
   literal='Wasyl Hudyma mniemany Ojciec przed ślubem swym wyznaje jego być synem [qualified transcription]'
   claimant=add('presumed_father_reference','presumed-father','Wasyl Hudyma',['birth'],'Hudyma','Named in marginal acknowledgment, not in parent column; no attendance asserted.')
   rel(claimant,'presumed_father_of',child,'birth','Marginal wording apparently acknowledges the child before his marriage; presumed father, not independently confirmed paternity. '+literal)
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'marginal_paternity_note',literal,None,'qualified','Parallel register contains the same marginal statement; no ordinary father relationship inferred.'))
  if dad_of_dad:
   grandfather=add('paternal_grandfather_reference','paternal-grandfather',dad_of_dad,['birth'],grand_surname(dad_of_dad) if explicit_pedigree else f_surname,'Explicit father-of-father phrase; presence or residence not asserted.')
   rel(grandfather,'father_of',dad,'birth','Explicit paternal filius phrase.')
  if dad_of_mom:
   grandfather=add('maternal_grandfather_reference','maternal-grandfather',dad_of_mom,['birth'],m_surname,'Mentioned in maternal phrase; presence or residence at event not asserted.')
   rel(grandfather,'father_of',mom,'birth','Explicit maternal paternal-name phrase.')
  if explicit_pedigree:
   for field,role,parent in [('paternal_grandmother','paternal_grandmother_reference',dad),('maternal_grandmother','maternal_grandmother_reference',mom)]:
    raw=r.get(field)
    if raw and parent:
     grandmother=add(role,field.replace('_','-'),raw,['birth'],grand_surname(raw),'Explicit mother-of-parent phrase; presence, residence and family-name continuity not inferred.')
     rel(grandmother,'mother_of',parent,'birth','Explicit maternal parentage in multigeneration birth entry.')
     # 1844 register explicitly states each grandmother's parents. Link each
     # to that grandmother, never directly to the child's parents or child.
     for suffix,predicate in [('father','father_of'),('mother','mother_of')]:
      great_field=field+'_'+suffix
      great_raw=r.get(great_field)
      if great_raw:
       great=add(great_field+'_reference',great_field.replace('_','-'),great_raw,['birth'],grand_surname(great_raw),'Explicit parent of the child’s named grandmother; presence or residence not asserted.')
       rel(great,predicate,grandmother,'birth','Explicit great-grandparent lineage through named grandmother.')


  for i,raw in enumerate([s.strip() for field in ('sponsor_1','sponsor_2') for s in r[field].split(';') if s.strip()],1):
   g=norm_g(raw.split()[0]); role='godfather' if g and g[2]=='M' else 'godmother' if g and g[2]=='F' else 'sponsor'
   mentioned=referenced_name(raw,'spouse')
   if original7709 and not mentioned and (explicit_spouse:=re.search(r'\buxor (Benedicti|Panteleimonis|Joachimi|Herasimi|Harasimi|Pakhomii) ([A-Za-zÀ-ž]+)',raw,re.I)) and '[?]' not in raw:mentioned=explicit_spouse.group(1)+' '+explicit_spouse.group(2)
   if (original7709 or gap956 or (gap955 and img>=4689)) and re.search(r'\b(?:uxor|vidua|filia)\b',raw,re.I):role='godmother'
   if gap955 and img==4693 and r['row']=='left row 5' and i==2:role='godmother';mentioned='Thomae Czajka'
   if gap955 and img==4636 and r['row']=='right row 5':
    role='godfather' if i==1 else 'godmother'
    if i==2:mentioned='Michaelis Janowski'
   if gap955 and img==4678 and r['row']=='right row 4':
    role='godfather' if i==1 else 'godmother'
   if gap955 and img==4650 and r['row']=='left row 1':
    # Titles precede the given names; exact row explicitly names both sponsors.
    role='godfather' if i==1 else 'godmother'
    if i==2:mentioned='Josephi Wolanski'
   s_surname=surname_token(raw) if not mentioned and not re.search(r'\b(uxor|consors|zona|filia)\b',raw,re.I) else None
   sponsor=add(role,f'sponsor-{i}',raw,['baptism'],s_surname)
   rel(sponsor,role+'_of',child,'baptism')
   if role in ('godfather','godmother') and sponsor and child:
    c.execute("DELETE FROM relationship_assertion WHERE record_id=? AND event_id=? AND subject_person_id=? AND object_person_id=? AND predicate='sponsor_of'",(rid,events['baptism'],sponsor,child))
   if mentioned:
    spouse=add('sponsor_spouse_reference',f'sponsor-{i}-spouse',mentioned,['baptism'],surname_token(mentioned),'Named as spouse of sponsor; presence or residence not asserted.')
    rel(spouse,'spouse_of',sponsor,'baptism','Explicit spouse phrase.')
   elif (original7709 or gap956 or (gap955 and img>=4660)) and (widow:=re.search(r'\bvidua post ([^ ]+ [^ ]+)',raw,re.I)):
    previous=add('sponsor_former_spouse_reference',f'sponsor-{i}-former-spouse',widow.group(1),['baptism'],surname_token(widow.group(1)),'Explicit widow reference; no presence asserted.')
    rel(previous,'former_spouse_of',sponsor,'baptism','Source explicitly names deceased spouse of sponsor.')
   elif (parent:=referenced_name(raw,'father')):
    ref=add('sponsor_parent_reference',f'sponsor-{i}-father',parent,['baptism'],surname_token(parent),'Named as father of sponsor; presence or residence not asserted.')
    rel(ref,'father_of',sponsor,'baptism','Explicit daughter phrase.')
  if gap955 and img==4678 and r['row']=='right row 4':
   eid=uid(rid+':supplemental-baptism-confirmation')
   events['supplemental_baptism_confirmation']=eid
   c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'supplemental_baptism_confirmation','18 Junii 850','1850-06-18','day','Gregorian (assumed)',r['locality_literal'],'Voloshcha parish (individual village not established)',None,rid))
   for oid,role in c.execute("SELECT id,role FROM observation WHERE source_record_id=? AND role IN ('child','godfather','godmother','sponsor')",(rid,)).fetchall():
    c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
   officer=add('supplemental_ceremony_officiant','supplemental-ceremony-officiant','Josephus Podluski Parochus r.g.c. in Popiele',['supplemental_baptism_confirmation'],'Podluski','Explicit signed supplemental ceremonies 18 June, not the initial March baptism.')
   rel(officer,'officiated_supplemental_ceremony',child,'supplemental_baptism_confirmation','Signed note records supplemental ceremonies of baptism and confirmation in presence of the named sponsors.')
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'supplemental_ceremony_date','18 Junii 850','1850-06-18','clear','Signed note; separate from recorded 11 March baptism.'))
 if original7709:
  assert c.execute("SELECT count(*) FROM record WHERE page_id=? AND record_type IN ('birth_and_baptism','stillbirth','birth_parallel')",(pg,)).fetchone()[0]==expected
 elif volume4 or gap956 or gap955 or gap954 or (img==4454 and not museum):
  assert c.execute("SELECT count(*) FROM record WHERE page_id=? AND record_type IN ('birth_and_baptism','stillbirth')",(pg,)).fetchone()[0]==expected
 else:assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==expected
 return expected
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON')
  for img in sorted(IMAGES):print(img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-953-births-img{img}.tsv',img))
  for page in sorted(MUSEUM_PAGES):print('museum',page,ingest(c,BASE/'transcriptions'/f'museum-2-22-births-p{page:02}.tsv',page,True))
  for page in sorted(MUSEUM23_PAGES):print('museum-2-23',page,ingest(c,BASE/'transcriptions'/f'museum-2-23-births-p{page:02}.tsv',page,'2-23'))
  for page in sorted(MUSEUM24_PAGES):print('museum-2-24',page,ingest(c,BASE/'transcriptions'/f'museum-2-24-births-p{page:02}.tsv',page,'2-24'))
  for img in sorted(GAP954_IMAGES):print('gap954',img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-954-births-gap-img{img}.tsv',img,gap954=True))
  for img in sorted(GAP956_IMAGES):print('gap956',img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-956-births-img{img}.tsv',img,gap956=True))
  for img in sorted(ORIGINAL7709_IMAGES):print('original7709',img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-7709-births-img{img:04}.tsv',img,original7709=True))
  for img in sorted(GAP955_IMAGES):print('gap955',img,ingest(c,BASE/'transcriptions'/f'tsdial-201-4a-955-births-img{img}.tsv',img,gap955=True))
  for img,anchor,sha,note in [(4626,'1007285','27c747f11e0607b9aab98a52c75aab775ab176eafc23c7e993b3a0ff9ffed96e','Blank death table and 1846 birth title page; no birth entries.'),(4617,'1007291','6f845e15041eaa171f8d27f0535b00cc1c172b5206d0638358e0a29ac56b29d7','Intentionally refilmed duplicate of image 4616; all six rows identical, no additional births.'),(4603,'1007331','d77fe13eb15032c86b1c5181976bafaab83bc61216f671727296fe5f5e23ad55','Intentionally refilmed duplicate of image 4602; no additional births.'),(4585,'1007281','f2adfd13372abe5e162d86cd6b374f2f3118dcff05bcccd2a039a155636232b4','Archive label: metric book, Voloshcha, 1843–1851, 98 folios.'),(4586,'1007273','02000ef3dee926d96cee2da2f95fb4a83b3f5113b9b140acb86a6a5347ef54e0','Archival foliation note; no vital records.'),(4594,'1007320','275c033bda6c09c09aaa0fce7cc295329d1ac6a27468fc58ddce3841ba1fcdf4','Both birth-register pages blank after final 1843 birth entries.')]:
   c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('955:page:'+str(img)),uid('955:source:births'),f'Image {img}',GAP955_URL+'#file-'+anchor,sha,'non_record',0,note))
  migrate_partial_kozma(c)
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('museum-2-23:page:51'),uid('museum-2-23:source'),'PDF page 51',MUSEUM23_URL+'#page=51','3084b71701b12e218d00f39e87845f22f39cd5b7eaf95566ed6ed34e83c3737b','non_record',0,'Back cover; volume III complete, last birth 9 May 1834.'))
  for page,sha,note in [(49,'7fb512ab159dad3fc1ad9edfc63f333dae46abc652c1d330c6db427653761241','Back cover; original volume IV ends 29 March 1842.'),(1,'83289ed881c76405c80381185f555cce05066e678d52da4bffd67cedf017aff0','Front cover: Liber natorum, Tom IV, 1834–42.'),(2,'5db59736a9b6e40f1d04f2b7a64e5b148f65f542801972976b1abbcdfac4f1b6','First birth page obscured by loose paper; same physical page is fully visible at PDF page 3. No duplicate entries.')]:
   c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('museum-2-24:page:'+str(page)),uid('museum-2-24:source'),f'PDF page {page}',MUSEUM24_URL+'#page='+str(page),sha,'non_record',0,note))
  for page,sha,note in [(1,'3b1e76270dc5df71dd4d5406b7737d8729d4a21d3df1a6e2462647cb595422bf','Front cover: Narodzonych Tom III, 1821–34.'),(2,'5ebcebfe5d06ec852d02e749550801892dccf43444e3c9f320726604e24aa069','Front endpapers, crossed-out year notation, no births.')]:
   c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('museum-2-23:page:'+str(page)),uid('museum-2-23:source'),f'PDF page {page}',MUSEUM23_URL+'#page='+str(page),sha,'non_record',0,note))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4450'),uid('source:1803-register'),'Image 4450',URL+'#file-1012580','fea1dae2a552ea95cc999b252fb284a9eafaa50275e61de41f7ecf56413b7520','non_record',0,'Intentionally refilmed duplicate of image4449 right, earlier birth register.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:4370'),uid('source:1803-register'),'Image 4370',URL+'#file-1012535','96993d0b510d32b839e15de223da9b5d0ceaf255751da2ed04e54c3d5a850e41','non_record',0,'Intentionally refilmed duplicate of image4369, same rows; not indexed again.'))
  for page,sha,note in [(1,'1c5abf51c9e80bea8add78ba8caa07a61700f0f862a813bb9ccb3dfad4c07a93','Front cover, title Narodzonych Tom II 1807–21.'),(2,'d5f2d8e9cd81346405022bd8c7ecb22aecfd9ac904e92fe92839918e1924c85d','Printed Latin and Polish instructions; birth date, house number assigned by military conscription official.'),(3,'d1d95834ce0fc5bc8312c586f2638a075b45b05132cd614775770bfa1b11b378','Printed instructions continue, including maternal maiden surname and sponsors.'),(51,'9d197158d65c23c61740d1d8da113b390bec6d9e965e8659bc7086f970c15fb5','Endpapers, modern note, no parish birth records.'),(52,'8fe0aabd1b52cde4a5f82eff351d335a91bd007a04742ad085ac6a47bed8be2c','Back cover; end of surviving volume.')]:
   c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('museum-2-22:page:'+str(page)),uid('museum-2-22:source'),f'PDF page {page}',MUSEUM_URL+'#page='+str(page),sha,'non_record',0,note))
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert not c.execute('PRAGMA foreign_key_check').fetchall()

# Selected complete original 6360 spreads preserve the register script.
if __name__=="__main__":
 from ingest_original6360 import ingest as ingest_6360
 ingest_6360()
