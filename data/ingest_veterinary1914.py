"""Public personless historical veterinary reports from original gazette scans."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(year,key): return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-veterinary'+year+':'+key))
ROWS=[
 ('1914-05-02','1914-05-09','1914-05-10','106','L.XVII.4059/70',11,'https://jbc.bj.uj.edu.pl/Content/31080/PDF/DIGCZAS002001_1914_106.pdf','3e7731713c3329b33f2e5ffdd4e7357ed0831a4725ac7b13a0feb396aaa793bb','cbb9deb04319ced3453ada3d1d18a12a25e3e6b0cee877d7d5717147db6f647d','Świerzb u koni','horse mange','10',None),
 ('1914-05-09','1914-05-16','1914-05-19','113','L.XVII.4231/70',11,'https://jbc.bj.uj.edu.pl/Content/31100/PDF/DIGCZAS002001_1914_113.pdf','55a7cbfe00a497645a01c5eac8d0348e2adf3900bee2e13ff4d39471858d1e9c','029adf5f3e7cf27d1f8c19595619608399cf413bf70f2817c80395100f001a5e','Wąglik','anthrax','11','1914-05-18'),
 ('1914-05-16','1914-05-23','1914-05-24','117','L.XVII.4461/70',20,'https://jbc.bj.uj.edu.pl/Content/31124/PDF/DIGCZAS002001_1914_117.pdf','ea9d856d68997f674de403dbf1461ed053f7ed684e9e5ec3076700365c183105','ce7b0b1a48337c1cb0e1658d3dbb6fe4534aa318b4cd7eb47c23a3c050410130','Świerzb u koni','horse mange','20',None),
 ('1914-05-23','1914-05-30','1914-05-31','123','L.XVII.4642/70',8,'https://jbc.bj.uj.edu.pl/Content/31158/PDF/DIGCZAS002001_1914_123.pdf','5df01be6ee401f2dedeb4ee33c184c6a85cefd81e98fba5dd21db82f9de73f9f','bcbdf52bbb3d5422634d9529a6f4a1938b60bbb8b21fc9a337f0f9e33775f6ef','Świerzb u koni','horse mange','8',None),
 ('1914-05-30','1914-06-06','1914-06-07','128','L.XVII.4873/70',11,'https://jbc.bj.uj.edu.pl/Content/31170/PDF/DIGCZAS002001_1914_128.pdf','00321152b2de1d186148bd3574a1b7904477b99386aa140e2329eb3c073d9511','b382d71bea1ab7380765e8441c10db1e9109271bdbc69267be1c83caa7c2ff62','Świerzb u koni','horse mange','11',None),
 ('1914-06-13','1914-06-20','1914-06-21','139','L.XVII.5330',7,'https://jbc.bj.uj.edu.pl/Content/31205/PDF/DIGCZAS002001_1914_139.pdf','afd2451478cab94eb2bee9feeeb0c8713833bcc97dc636f08df40e3d6fc6154d','6b118c55f75eea749bde4c7fb329131beab319b44bbaac82bb5cc7e75478e512','Świerzb u koni','horse mange','7',None),
 ('1913-07-12','1913-07-19','1913-07-22','166','L.XVII.5989/70',10,'https://jbc.bj.uj.edu.pl/Content/28103/PDF/DIGCZAS002001_1913_166.pdf','4bfeb717abfaa2e2f917ce4f067b0c535d122ef3d17990786423de1ba2f163e2','3755acd3a64e23a3da57e1b589f476eff6bbfe66273cb6a8bd67c25adb3a9146','Wąglik','anthrax','10',None),
 ('1914-06-06','1914-06-13','1914-06-14','133','L.XVII.5096',7,'https://jbc.bj.uj.edu.pl/Content/31188/PDF/DIGCZAS002001_1914_133.pdf','cc333db41b4fccad98ad090d51051d0c1266869caa01e284eee8815768a1fbcb','69a459053718418eb818b1cd7814f0ef297403000f5a0483ce09785b3d0b0106','Świerzb u koni','horse mange','7',None),
 ('1917-10-20','1917-10-27','1917-11-01','249','L.25.594/12.275 (XVII.)',6,'https://www.jbc.bj.uj.edu.pl/Content/31725/PDF/DIGCZAS002001_1917_249.pdf','bdc50ba5b4a6713f3a6795a11fd5589ff685166a5e1af3006985338e0dd03901','09c662e7e07f73c790bd0d601d462e2af5bbdc7a057232b0c2ee006ad77aa124','Pryszczyca','foot-and-mouth disease','6',None,'5'),
]
def ingest(c):
    typ='livestock_disease_report'
    for start,end,pub,issue,report,page,url,sha,psha,disease,eng,headpage,footer,*count in ROWS:
        year=pub[:4]
        farms=count[0] if count else '1'
        locality=f'Wołoszcza ({farms} zagr.)'
        sid,pg,rid,eid=[uid(year,issue+':'+key) for key in ('source','page','record','event')]
        ref=f'Gazeta Lwowska {year} nr.{issue} — aggregate veterinary report'
        title=f'Gazeta Lwowska, {pub} (masthead), no. {issue}, p. {page}, official veterinary table {report}'
        c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,sha,'original','Latn','Original Jagiellonian Digital Library scan, masthead, report heading and exact local entry visually verified.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Printed p. {page}, official veterinary table',url+f'#page={page}',psha,'verified',1,'Sambor district local aggregate only; no personal data, other locality rows excluded.'))
        locator=f'Sambor district — {disease} — local excerpt'
        raw=f'{disease} | Sambor | {locality}'
        note='Official veterinary status report based on district returns. One affected farmstead (zagr.) is reported, not one animal or person; no owner or numbered house identified. The event date is the reporting period end, not outbreak onset. Repeated entries are distinct status snapshots, not necessarily distinct or continuous outbreaks, and do not establish the same farmstead.'
        if farms!='1':note=note.replace('One affected farmstead (zagr.) is reported, not one animal or person','Five affected farmsteads (zagr.) are reported, not five animals or people')
        if footer:note+=' Issue masthead reads 19 May; the local page footer reads 18 May 1914. Both publication-date readings retained; reporting period unambiguous.'
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,locator,typ,raw,'Latn','clear',note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,end,end,'day','Gregorian',locality,'Voloshcha',None,rid))
        fields={'disease_as_written':disease,'disease_english':eng,'district':'Sambor','locality_as_written':locality,'affected_farmsteads':farms,'report_window_start':start,'report_window_end':end,'publication_date':pub,'report_reference':report,'heading_page':headpage,'measure':'reported affected locality, not onset or new case count','scope':'aggregate veterinary, no individuals or houses'}
        if footer:fields['publication_date_page_footer']=footer
        for key,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,key,v,v,'clear',None))
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
