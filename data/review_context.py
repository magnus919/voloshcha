"""Read-only relationship-based reconciliation leads.

Review the cited source rows before accepting a decision. Household number alone
does not identify a physical building, and repeated names may be distinct.
"""
import itertools,json,sqlite3
from collections import defaultdict
from pathlib import Path

def candidates(c):
    # Explicit relationship predicates alone are not proof of an identity match.
    # Pair their shared endpoints with original role and name evidence.
    groups=defaultdict(list)
    for row in c.execute("""SELECT DISTINCT a.object_person_id,a.predicate,a.subject_person_id,
      o.role,o.name_as_written,p.locator,r.row_locator,e.date_normalized,e.house_number_original,
      n.name FROM relationship_assertion a
      JOIN observation o ON o.person_id=a.subject_person_id AND o.source_record_id=a.record_id
      JOIN record r ON r.id=a.record_id JOIN page p ON p.id=r.page_id
      JOIN event e ON e.id=a.event_id
      LEFT JOIN name_form n ON n.observation_id=o.id AND n.kind='latin_alias'
      WHERE a.status IN ('observed','confirmed') AND a.predicate IN ('father_of','spouse_of','mother_of')
      ORDER BY e.date_normalized"""):
        groups[(row[0],row[1])].append(row)
    for (target,predicate),rows in groups.items():
        for l,r in itertools.combinations(rows,2):
            if l[2]==r[2] or l[-1]!=r[-1] or not l[-1]:continue
            yield {'kind':'shared_explicit_relationship','target':target,'predicate':predicate,
                   'candidate_uuids':[l[2],r[2]],'observations':[l[3:],r[3:]]}
    # Repeated godparents for siblings: independently reconciled parent UUID
    # provides contextual support. Given-name-only women cannot be identified by
    # this test and remain separate unless spouse/parent evidence is reviewed.
    groups=defaultdict(list)
    for row in c.execute("""SELECT DISTINCT f.person_id,o.role,n.name,o.person_id,
      p.locator,r.row_locator,e.date_normalized,e.house_number_original,o.name_as_written
      FROM observation o JOIN name_form n ON n.observation_id=o.id AND n.kind='latin_alias'
      JOIN record r ON o.source_record_id=r.id JOIN page p ON p.id=r.page_id
      JOIN observation f ON f.source_record_id=r.id AND f.role='father'
      JOIN event e ON e.source_record_id=r.id AND e.event_type='baptism'
      WHERE o.role IN ('godfather','godmother') AND instr(n.name,' ')>0 ORDER BY e.date_normalized"""):
        groups[row[:3]].append(row)
    for (parent,role,name),rows in groups.items():
        for l,r in itertools.combinations(rows,2):
            if l[3]==r[3]:continue
            yield {'kind':'repeated_sibling_sponsor','parent':parent,'role':role,'name':name,
                   'candidate_uuids':[l[3],r[3]],'observations':[l[4:],r[4:]]}
    # A death with the same child name, father, household and compatible age
    # is a relatively strong lead; role and age checks prevent father/son merges.
    records=defaultdict(dict)
    for row in c.execute("""SELECT DISTINCT e.event_type,e.date_normalized,e.house_number_original,
      p.locator,r.row_locator,o.role,o.person_id,o.name_as_written,o.age_literal,n.name
      FROM event e JOIN record r ON e.source_record_id=r.id JOIN page p ON p.id=r.page_id
      JOIN observation o ON o.source_record_id=r.id
      LEFT JOIN name_form n ON n.observation_id=o.id AND n.kind='latin_alias'
      WHERE (e.event_type='birth' AND o.role IN ('child','father') OR
      e.event_type='death' AND o.role IN ('deceased','father','related'))
      AND e.house_number_original IS NOT NULL ORDER BY e.date_normalized"""):
        records[row[:5]][row[5]]=row[6:]
    groups=defaultdict(list)
    for key,roles in records.items():
        kid=roles.get('child') or roles.get('deceased')
        dad=roles.get('father') or roles.get('related')
        if not kid or not dad or not kid[-1] or not dad[-1]:continue
        groups[(key[2],kid[-1],dad[-1])].append((key,kid,dad))
    for (house,child,father),rows in groups.items():
        for l,r in itertools.combinations(rows,2):
            if l[0][0]==r[0][0] or l[1][0]==r[1][0]:continue
            b,d=(l,r) if l[0][0]=='birth' else (r,l)
            if b[0][1]>d[0][1]:continue
            try:
                age=float(d[1][2].split()[0]); age_diff=abs(int(d[0][1][:4])-int(b[0][1][:4])-age)
            except (ValueError,AttributeError,IndexError):continue
            if age_diff>1.5:continue
            yield {'kind':'birth_death_household','house':house,'child_name':child,'father_name':father,
                   'candidate_uuids':[b[1][0],d[1][0]],'observations':[b,d],
                   'age_year_difference':age_diff}
if __name__=='__main__':
    with sqlite3.connect(f"file:{Path(__file__).parent/'voloshcha.sqlite'}?mode=ro",uri=True) as c:
        for candidate in candidates(c):print(json.dumps(candidate,ensure_ascii=False))
