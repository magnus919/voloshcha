"""Two contemporary documentary reports of one 1903 school-building grant."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-zady-grant1903:'+key))
def ingest(c):
    press_url='https://jbc.bj.uj.edu.pl/Content/133708/PDF/NDIGCZAS000043_1903_334.pdf'
    report_url='https://jbc.bj.uj.edu.pl/Content/35610/PDF/DIGCZAS002004_08_2_001.pdf'
    grant=uid('grant')
    entries=[
       ('press','Dziennik Polski 1903 nr.334 — Zady school grant','Dziennik Polski, 21 July 1903, no. 334 (afternoon edition), p. 2, Z krajowej rady szkolnej',press_url,'d8248622a4dc3ab04b2a7a6210b57bd13593cc25b1510bf45677894a629d7d7c',2,'Printed p. 2, col. 5','e16b70c9893008c86c50e9bbbb00aa6cef01c20df8ff5c0252c233efe46f395c','Item 14 — Przysiółek Zady ad Wołoszcza','21 lipca 1903','1903-07-21',
        'Wydział krajowy zgodnie z wnioskiem rady szkolnej kraj. przyznał na rok 1903 z fundacji pod nazwą „fundusz szkół ludowych pod nazwą „fundusz szkół ludowych z r. 1872“ jednorazowe bezzwrotne zasiłki na budowę szkół następującym gminom: […] 14. Przysiółek Zady ad Wołoszcza okr. Sambor 600 k., […]',
        'Contemporary newspaper report of the regional executive granting a one-time nonrepayable school-building subsidy of 600 crowns for 1903 to Zady, a hamlet of Voloshcha, on the school council’s proposal. This is the publication date; the decision day is not specified. The official 1904 financial report corroborates disbursement of this SAME grant. It is not evidence of a second grant, school completion, a specific building, or a named beneficiary.',
        {'report_role':'contemporaneous grant announcement','corroborating_source':report_url+'#page=92','amount_basis':'600 crowns for Zady alone'}),
       ('official','1904 Wydział Krajowy financial report — Zady school grant','Wydział Krajowy, Sprawozdanie Wydziału Krajowego z czynności urzędowych, LW 73.819/04, Alegat 1 (Lwów, 23 July 1904), printed pp. 59–60',report_url,'badd1009bc8c80e2c96c830043b13b8e788f944ca50a52e4d4a75c4bee09fab9',92,'Printed p. 60; PDF p. 92','4f3808dbed0a314db7b823021efcca7761effe7bf7a6dfe5ed1da0bc770438d9','Fundusz szkół ludowych z roku 1872 — 600 K grant','23 lipca 1904','1904-07-23',
        'Odsetki od efektów w roku 1903 przyniosły dochodu 8.128 K 02 g, z którego rozdzielono tytułem bezzwrotnych zasiłków na budowę szkół, a to: […] po 600 K gminom: Posada nowomiejska i Wołoszcza dla przysiółka Zady … 1.200 […] Ogółem rozdzielono w roku 1903 … 8.100 K — g.',
        'Official government financial report dated 23 July 1904 confirms the distribution of the SAME 600-crown school-building subsidy reported in the July 1903 newspaper. The 1,200 crowns shown are the combined sum for two towns; only 600 belongs to Zady. The report date is not the grant date, which is known to financial year 1903 only. No actual completion date, house number or person named. The fund heading is on the preceding page.',
        {'report_role':'official financial confirmation of the same grant','corroborating_source':press_url+'#page=2','fund_heading_source':report_url+'#page=91','amount_basis':'600 crowns for Zady alone; not combined 1,200'})]
    for key,ref,title,url,sha,page,loc,psha,row,date,normalized,raw,note,fields in entries:
        sid=uid(key+':source');pg=uid(key+':page');rid=uid(key+':record');eid=uid(key+':event')
        c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,sha,'original','Latn','Original Jagiellonian Digital Library scan; masthead/title and relevant text visually verified.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,url+f'#page={page}',psha,'verified',1,'Original local entry verified; independent documentary report of one school grant.'))
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,row,'school_funding_report',raw,'Latn','clear',note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'school_funding_report',date,normalized,'day','Gregorian','Zady ad Wołoszcza','Zady (hamlet of Voloshcha)',None,rid))
        for k,v in {**fields,'grant_identity_key':grant,'grant_year':1903,'amount_crowns':600,'grant_type':'one-time nonrepayable school construction subsidy','fund_as_written':'Fundusz szkół ludowych z roku 1872','recipient':'Wołoszcza for hamlet Zady','same_underlying_payment':'yes; not a separate grant'}.items():
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),'clear',None))
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
