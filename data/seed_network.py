"""Source-reviewed demo rows. Run once, idempotently, on a seeded SQLite DB."""
import sqlite3, uuid, datetime
from pathlib import Path
db=Path(__file__).with_name("voloshcha.sqlite")
c=sqlite3.connect(db); c.execute("PRAGMA foreign_keys=ON")
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
def uid(key): return str(uuid.uuid5(uuid.NAMESPACE_URL,"voloshcha-population:"+key))
def person(key,cy,latin):
 p=uid("demo-person:"+key)
 c.execute("INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)",(p,now,"provisional"))
 if cy:
  for name,script,kind in [(cy,"Cyrl","canonical_ukrainian"),(latin,"Latn","latin_alias")]:
   c.execute("INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)",(uid(p+kind),p,None,name,script,'uk',kind,'proposed','Modern normalized name; historical script is preserved on observations.'))
 return p
people={}
for t in [
 ("fedor","Федір Нечипор","Fedir Nechypor"),("alexius","Олексій Нечипор","Oleksii Nechypor"),("anna","Анна Каламон","Anna Kalamon"),
 ("basilius","Василь Крупач","Vasyl Krupach"),("stebelska","Анна Стебельська","Anna Stebelska"),
 ("cosmas","Кузьма Нечипор","Kuzma Nechypor"),("unknown-maria",None,None),("maria","Марія Пінчак","Mariia Pinchak"),
 ("panko","Пантелеймон Пінчак","Panteleimon Pinchak"),("czayka","Марія Чайка","Mariia Chaika"),("godfather","Василь Нечипор","Vasyl Nechypor"),("godmother","Анна Чайка","Anna Chaika"),
 ("marriage-mother","Марія Каламон","Mariia Kalamon"),("lukas",None,None),("thomas","Тома Чайка","Toma Chaika")]:
 people[t[0]]=person(*t)
def record(ref,title,base,sha,edition,page_num,row,kind,date,precision,house,transcript,participants,notes):
 sid=uid(ref);pg=uid(ref+':'+page_num);rid=uid(ref+':'+page_num+':'+row)
 c.execute("INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)",(sid,ref,title,base.split('#')[0],sha,edition,"Latn","Link to holding institution; no original image redistribution."))
 c.execute("INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)",(pg,sid,page_num,base,sha,"partial",None,"Selected source-reviewed row; full page not transcribed yet."))
 c.execute("INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)",(rid,pg,row,kind,transcript,"Latn","qualified",notes))
 eid=uid(rid+':'+kind)
 c.execute("INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,kind,None,date,precision,"Gregorian (assumed)","Voloshcha","Voloshcha",house,rid))
 for key,role,name,age in participants:
  pid=people[key];oid=uid(rid+':'+role+':'+key)
  c.execute("INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)",(oid,rid,pid,role,name,"Latn",age,None))
  c.execute("INSERT OR IGNORE INTO event_participation VALUES(?,?,?)",(eid,oid,role))
  c.execute("INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)",(uid(oid+':name'),pid,oid,name,"Latn",None,"as_written","observed",None))
 return rid,eid
r,e=record("Voloshcha museum 2-23","Births 1821–1834","https://kamenyar.info/wp-content/uploads/2025/01/2-23-stysneno.pdf#page=16","0d5e6b82afb3e58b3c88d0808cdec7b2b4b8a52cfb36667378e014fad856f067","original","PDF page 16","left row 3","birth","1824-06-18","day","65","18 June | 65 | Theodorus | Alexius Necypor | Anna Kalamonowa | Basilius Krupacz | Anna Stebelska",[
 ("fedor","child","Theodorus Necypor",None),("alexius","father","Alexius Necypor",None),("anna","mother","Anna Kalamonowa",None),("basilius","godfather","Basilius Krupacz",None),("stebelska","godmother","Anna Stebelska",None)],"Selected source transcription; born and baptized same day, certificate extract noted 1860 no.13.")
def rel(a,verb,b,r,e,status="observed",note=None):
 c.execute("INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)",(uid(r+a+verb+b),people[a],verb,people[b],e,r,status,note))
for key,role in [("alexius","father"),("anna","mother"),("basilius","godfather"),("stebelska","godmother")]:rel(key,role+"_of","fedor",r,e)
# Separately preserve religious event on same source row.
bapt=uid(r+':baptism'); c.execute("INSERT OR IGNORE INTO event SELECT ?, 'baptism',date_original,date_normalized,date_precision,calendar,locality_original,locality_normalized,house_number_original,source_record_id FROM event WHERE id=?",(bapt,e));c.execute("INSERT OR IGNORE INTO event_participation SELECT ?,observation_id,role FROM event_participation WHERE event_id=?",(bapt,e))
r,e=record("Voloshcha museum 2-23","Births 1821–1834","https://kamenyar.info/wp-content/uploads/2025/01/2-23-stysneno.pdf#page=5","0d5e6b82afb3e58b3c88d0808cdec7b2b4b8a52cfb36667378e014fad856f067","original","PDF page 5","right bottom row","birth","1821-11","month","65","November | 65 | Cosmian | Alexius Necypor | Anna Kalamonowa | Basilius Krupacz | Maria",[
 ("cosmas","child","Cosmian Necypor",None),("alexius","father","Alexius Necypor",None),("anna","mother","Anna Kalamonowa",None),("basilius","godfather","Basilius Krupacz",None),("unknown-maria","godmother","Maria",None)],"Day uncertain, surname of godmother unclear; same parents and house number as 1824 entry, parent identities provisionally reconciled.")
for key,role in [("alexius","father"),("anna","mother"),("basilius","godfather"),("unknown-maria","godmother")]:rel(key,role+"_of","cosmas",r,e)
r,e=record("TsDIAL 201/4a/954","Voloshcha and Mainicz, births 1831–1842","https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-1011722","6f6a0a3ed4099b9914c387558fc5a549baf584db4ff6ecc7c1df565daa981ae7","certified_copy","Image 4474","left row 2","birth","1835-01-08","day","57","Maria Pinczak | Pantelemon Pinczak | Maria Czayka | Basilius Necypor | Anna Czayka",[
 ("maria","child","Maria Pinczak",None),("panko","father","Pantelemon Pinczak",None),("czayka","mother","Maria Czayka",None),("godfather","godfather","Basilius Necypor",None),("godmother","godmother","Anna Czayka",None)],"Original archived historical copy, selected source transcription.")
for key,role in [("panko","father"),("czayka","mother"),("godfather","godfather"),("godmother","godmother")]:rel(key,role+"_of","maria",r,e)
r,e=record("Voloshcha museum 2-19","Marriages 1835–1862","https://kamenyar.info/wp-content/uploads/2025/01/pdf24_2-19-stysneno.pdf#page=47","c27cf0da6664848807318bfce63e2c1502120b3655424a967ea18c278211da55","original","PDF page 47","right row 2","marriage","1861-06-23","day","101; 70","Theodorus Necypor 37 | Alexius Necypor | Maria de progenie Halamon | Maria 26 | Pantaleimon Pinczak | Maria de progenie Czayka | Lukas [unclear] | Thomas Czayka",[
 ("fedor","groom","Theodorus Necypor","37"),("alexius","groom_father","Alexius Necypor",None),("marriage-mother","groom_mother","Maria de progenie Halamon",None),("maria","bride","Maria","26"),("panko","bride_father","Pantaleimon Pinczak",None),("czayka","bride_mother","Maria de progenie Czayka",None),("lukas","witness","Lukas [surname unclear]",None),("thomas","witness","Thomas Czayka",None)],"Birth and marriage names, ages and father correspond; groom mother given name conflicts with Anna in birth record, preserve as separate unresolved identity.")
rel("fedor","spouse_of","maria",r,e,"confirmed","Corroborating birth ages, names, parent records and marriage; preserve conflicting groom maternal claim separately.")
rel("alexius","father_of","fedor",r,e)
rel("marriage-mother","mother_of","fedor",r,e,"hypothesis","As stated in marriage; conflicts with birth naming Anna. Do not resolve silently.")
c.commit(); assert c.execute("PRAGMA integrity_check").fetchone()[0]=="ok";assert not c.execute("PRAGMA foreign_key_check").fetchall()
print("People:",c.execute("SELECT count(*) FROM person").fetchone()[0],"events:",c.execute("SELECT count(*) FROM event").fetchone()[0])
