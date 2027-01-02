"""Four evidence-reviewed adult identities in independently recorded 1877/1879 births.
The children remain distinct; neither entry names a biological father.
"""
import sqlite3
from pathlib import Path
from reconcile import apply
BASE=Path(__file__).resolve().parent
RECORDS={"06b002fe-aafa-5a44-8798-b9c72f5fc9cd","41532a0f-c02b-5577-8c3d-d6579c338396"}
LATER_RECORD="a82c999b-dd0d-5317-8b43-58f566f5706b" # independently corroborated 1880 entry 300
OSIAS_RECORD="f1ebd177-3dd6-53c9-b4b6-74e2df8c020f" # independently corroborated 1881 entry 319
FREIDE_RECORD="1e8e0f2d-db1a-5214-87c3-c60f9c1abb97" # independently corroborated 1886 entry 160
DECISIONS=[
 ("4c2177d9-b332-55d4-9d19-3c4f28c00c18","41cf36fd-7ee3-58d9-8e39-13dd507e7250","mother"),
 ("1d7230e8-82b2-5f15-83ff-28429e62668f","c121c562-12c4-5a3a-a39c-69d55a99dcf5","maternal_grandfather_reference"),
 ("03ee33a1-3ea2-54ce-93c4-5fab2d906e5c","204a1850-4c55-5a9c-a83c-5ebd0a90bc1f","maternal_grandmother_reference"),
 ("52a87475-c97c-59ac-a398-0db7b5d51ad3","7086961f-4e8f-5696-8925-0806e8410ca4","mother_religious_spouse_reference"),
]
REASON="AGAD PL 1/300/1082 entry 235 (1877) and PL 1/300/1084 entry 71 (1879): independent original mother columns identify Reche Badian in Woloszcza, named religious-rite spouse Hersch Gerstman/Gers[l/t]man, daughter of Chaim and Hudie Badian, local estate lessees. Both witness columns identify Haim/Chaim Badian in the same locality. Shared parental pair, spouse, locality and explicit roles corroborate adult identity; separate children and source observations remain, father fields blank. No paternity or physical property identity inferred."
def review(c):
 for a,b,role in DECISIONS:
  seen={r[0] for r in c.execute('SELECT source_record_id FROM observation WHERE person_id IN (?,?) AND role=?',(a,b,role))}
  assert seen in (RECORDS, RECORDS | {LATER_RECORD}, RECORDS | {LATER_RECORD, OSIAS_RECORD}, RECORDS | {LATER_RECORD, OSIAS_RECORD, FREIDE_RECORD}),(a,b,seen)
  for later in (LATER_RECORD, OSIAS_RECORD, FREIDE_RECORD):
   if later in seen:
    assert c.execute("SELECT person_id FROM observation WHERE source_record_id=? AND role=?", (later,role)).fetchall()==[(a,)], (a,role,later)
  apply(c,a,b,REASON+" Role: "+role+'.', '2027-01-02T01:03:00Z')
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
 print('Reconciled four adult Badian family identities; two distinct birth records and all source observations preserved.')
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON');review(c)
