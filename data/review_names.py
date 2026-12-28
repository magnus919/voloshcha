"""Inspect ambiguous name groups with complete dated source evidence.

The group count is a triage metric, not an estimated duplicate count. No writes.
"""
import argparse,json,sqlite3
from pathlib import Path
from collections import defaultdict

def groups(c,name=None,limit=20):
    by=defaultdict(set)
    for alias,pid in c.execute("""SELECT DISTINCT n.name,n.person_id FROM name_form n
      JOIN person p ON p.id=n.person_id WHERE n.kind='latin_alias'
      AND instr(n.name,' ')>0 AND p.redirected_to IS NULL"""):
        by[alias].add(pid)
    keys=[k for k,v in by.items() if len(v)>1 and (not name or name.casefold() in k.casefold())]
    for k in sorted(keys,key=lambda k:(-len(by[k]),k))[:limit]:
        people=[]
        for pid in sorted(by[k]):
            rows=c.execute("""SELECT DISTINCT p.locator,r.row_locator,e.date_normalized,
              e.house_number_original,o.role,o.name_as_written,o.age_literal,r.exact_transcription,
              p.canonical_url FROM observation o JOIN record r ON r.id=o.source_record_id
              JOIN page p ON p.id=r.page_id JOIN event_participation ep ON ep.observation_id=o.id JOIN event e ON e.id=ep.event_id
              WHERE o.person_id=? ORDER BY e.date_normalized""",(pid,))
            people.append({'person_uuid':pid,'observations':[list(r) for r in rows]})
        yield {'name':k,'profiles':len(people),'evidence':people}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name');p.add_argument('--limit',type=int,default=20);a=p.parse_args()
    with sqlite3.connect(f"file:{Path(__file__).parent/'voloshcha.sqlite'}?mode=ro",uri=True) as c:
        for g in groups(c,a.name,max(1,a.limit)):print(json.dumps(g,ensure_ascii=False))
