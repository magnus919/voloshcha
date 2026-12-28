"""Read-only candidate queue; matching names/house numbers are leads, never merge decisions."""
import sqlite3, json, itertools
from collections import defaultdict
from pathlib import Path
def candidates(c):
    people=defaultdict(list)
    for row in c.execute("""SELECT DISTINCT o.person_id,n.name,e.date_normalized,e.house_number_original,e.locality_original,o.role,o.source_record_id,o.name_as_written
    FROM observation o JOIN name_form n ON n.person_id=o.person_id JOIN event_participation ep ON ep.observation_id=o.id JOIN event e ON e.id=ep.event_id
    WHERE n.kind='latin_alias' AND instr(n.name,' ')>0 AND instr(n.name,'[')=0"""):
        people[row[1]].append(row)
    for name, rows in sorted(people.items()):
        groups=defaultdict(list)
        for row in rows:groups[row[0]].append(row)
        for a,b in itertools.combinations(sorted(groups),2):
            left,right=groups[a],groups[b]
            if {r[6] for r in left}&{r[6] for r in right}:continue
            if all(any(r[5]=='deceased' for r in group) for group in (left,right)):continue
            if all(any(r[5]=='child' for r in group) for group in (left,right)):continue
            shared=sorted({(r[3],r[4] or '') for r in left if r[3]}&{(r[3],r[4] or '') for r in right if r[3]})
            yield {'name':name,'candidate_uuids':[a,b],'shared_number_locality':shared,'observations':[left,right]}
if __name__=='__main__':
    with sqlite3.connect(f"file:{Path(__file__).parent/'voloshcha.sqlite'}?mode=ro",uri=True) as c:
        for pair in sorted(candidates(c),key=lambda x:(not bool(x['shared_number_locality']),x['name'])):
            print(json.dumps(pair,ensure_ascii=False))
