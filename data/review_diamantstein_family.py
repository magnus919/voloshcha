"""Review three contemporaneous, independent maternal-family records; original roles persist."""
import sqlite3
from pathlib import Path
from reconcile import apply
BASE=Path(__file__).resolve().parent
R77='c33011f3-670e-5790-99ce-c599a98f87e6';R78='346ae57c-70e2-57ff-9bc3-c5f56e24ad80';R79='cc5ce32a-7ecd-5243-bb34-d688733a89b7'
FAMILIES=[
 ('b9b58b6a-b553-57e0-941c-8994bd67b4c2','193cccf2-e0d1-590b-963e-29dce69b7746','967c00b5-7b3a-5ef0-b985-ef5a238cda5f','mother'),
 ('d7da88ff-9c4f-5d07-b509-e3fb2ce97624','68add077-403e-581d-940d-ce497543c6b6','a5468d58-4d4b-5241-be09-04dc0349cc43','maternal_grandfather_reference'),
 ('f1dfb8d1-5be9-55c8-9322-822336b702bb','0adb09f5-938f-5773-9e8d-c72690af0c62','7f54e9d5-bea4-5a98-a55c-e1e7f6b18635','maternal_grandmother_reference')]
BASE_REASON='AGAD PL 1/300/1082 no38 (1877), 1083 no292 (1878), 1084 no265 (1879): each independent original names Feige Diamant(en)stein in Woloszcza and explicitly her parents Josef and Lea, estate owners. 1877 owners in Woloszcza, 1878/1879 in Łąka. Repeated exact family constellation with compatible chronology supports identity; residence and name variants retained. Separate children and blank father columns; no paternity or property continuity inferred.'
ISRAEL_REASON='Independent AGAD 1877 no38, 1878 no292 and 1879 no265 identify Israel Weinfeld repeatedly associated with Feige Diamant(en)stein in the same local community: employer, local estate sub-lessee witness, and religious-rite spouse/local estate lessee, respectively. Context and exact name support identity; preserve each role as separate source assertion. Ekul Weinfeld (qualified 1878 spouse reading) and Isaak Weinfeld (1877 witness) stay distinct; no biological father inferred.'
def review(c):
 for first,second,third,role in FAMILIES:
  seen={r[0] for r in c.execute('select source_record_id from observation where person_id in (?,?,?) and role=?',(first,second,third,role))}
  assert {R77,R78,R79}<=seen,(role,seen)
  for p in [second,third]:apply(c,first,p,BASE_REASON+' Role: '+role+'.','2027-01-02T01:28:00Z')
 a,b,d='8d0151d0-a0bb-504e-adb5-5724ecd5d6e5','46f40f90-2bf4-53e9-8746-8240f7399bca','ffd499ff-f04a-5b72-8c18-2c3e26077a63'
 seen={tuple(r) for r in c.execute('select source_record_id,role from observation where person_id in (?,?,?) and name_as_written=?',(a,b,d,'Israel Weinfeld'))}
 assert {(R77,'mother_employer_reference'),(R78,'sandek_or_witness'),(R79,'mother_religious_spouse_reference')}<=seen
 for p in (b,d):apply(c,a,p,ISRAEL_REASON,'2027-01-02T01:28:00Z')
 assert not c.execute('pragma foreign_key_check').fetchall()
 print('Reconciled eight corroborated adult identities across three original family records; children and separate Weinfeld readings retained.')
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=on');review(c)
