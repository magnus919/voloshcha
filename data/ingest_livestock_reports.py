"""Original official district veterinary status reports, no identifying records."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-livestock:'+k))
def ingest(c):
    entries=[
      ('1891-09-03','1891-09-06',None,'Gazeta Lwowska 1891 nr.203 — veterinary report','Gazeta Lwowska, 6 September 1891, no. 203, p. 8, official veterinary table, reports through 3 September 1891','https://jbc.bj.uj.edu.pl/Content/38293/PDF/DIGCZAS002001_1891_203.pdf','0031f11f53e8c58cc54a48d4035034f1d6a57089545a0753279272278d6f72fb',8,'543d5d711e757979059d3cb8c1ea8957d798c4d6cb4780aec4e66e55803ef159','Zaraza pyskowa i racicowa','foot-and-mouth disease','Wołoszcza, Zady ad Wołoszcza','Voloshcha and Zady',None),
      ('1897-10-10','1897-10-14','1897-10-03','Gazeta Lwowska 1897 nr.234 — veterinary report','Gazeta Lwowska, 14 October 1897, no. 234, p. 10, official veterinary table L. 88.180, reports 3–10 October','https://jbc.bj.uj.edu.pl/Content/19729/PDF/DIGCZAS002001_1897_234.pdf','e498706f801384adabcddb2cbcccccc45447352528b2f27b6cce624e65c525aa',10,'807bb57a3032c3193f384f8f2473c19bd53e354c2202e7ea68dd622513dcc839','Pomór świń','swine plague (historical category)','Wołoszcza','Voloshcha',None),
      ('1897-11-17','1897-11-21','1897-11-10','Gazeta Lwowska 1897 nr.266 — veterinary report','Gazeta Lwowska, 21 November 1897, no. 266, p. 10, official veterinary table L. 101.261, reports 10–17 November','https://jbc.bj.uj.edu.pl/Content/19781/PDF/DIGCZAS002001_1897_266.pdf','981e9ba58faf2ec110580512ffd7b102e48f621f037141ac4a64c4f928a38f76',10,'745ead0c3e8d0c497fdc5250e72e584f6f7a6ef6b41aa03a217c8317df23729d','Pomór świń','swine plague (historical category)','Wołoszcza','Voloshcha',None),
      ('1909-07-17','1909-07-20','1909-07-10','Gazeta Lwowska 1909 nr.162 — aggregate veterinary report','Gazeta Lwowska, 20 July 1909, no. 162, p. 9, official veterinary table L. XVII 4283/70, reports 10–17 July','https://jbc.bj.uj.edu.pl/Content/24242/PDF/DIGCZAS002001_1909_162.pdf','cf389cafb8766039d6f9caad3b86290179c517ab243a502a80dd76596d7f0878',9,'9e1d323ed206573624df0b7e1d69464b5fa3b33b72565462e534646667dbf1b6','Wąglik','anthrax','Wołoszcza (8 zagr.)','Voloshcha',8)]
    for date,pub,start,ref,title,url,sha,page,psha,disease,english,local,loc,holdings in entries:
        sid=uid(date+':source');pg=uid(date+':page');rid=uid(date+':record');eid=uid(date+':event')
        citation=url+f'#page={page}'
        c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,sha,'original','Latn','Original Jagiellonian Digital Library scan, masthead and exact official table row visually verified.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Printed p. {page}, official veterinary table',citation,psha,'verified',1,'Sambor district only; the row’s local entries are transcribed, other localities excluded.'))
        row='Sambor district — '+disease+' — local excerpt'
        raw=disease+' | Sambor | '+local
        note='Official veterinary status report based on district returns. Event date is the end of the specified reporting period, not an outbreak onset. The publication date is recorded separately. No individual animal, person, owner or numbered house is named. No separate outbreak count or duration is inferred.'
        if date.startswith('1897'):note+=' Other official returns also list Voloshcha under Pomór świń; distinct status snapshots, not necessarily distinct or continuous outbreaks. The historical category is retained without inferring a precise modern pathogen.'
        if holdings is not None:note+=' The original states eight affected farmsteads (zagr.), not eight animals or people. Only the historical village-wide count is published.'
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,row,'livestock_disease_report',raw,'Latn','clear',note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'livestock_disease_report',date,date,'day','Gregorian',local,loc,None,rid))
        fields={'disease_as_written':disease,'disease_english':english,'district':'Sambor','locality_as_written':local,'report_window_end':date,'publication_date':pub,'measure':'reported affected locality, not onset or new case count','scope':'aggregate veterinary, no individuals or houses'}
        if start:fields['report_window_start']=start
        if holdings is not None:fields['affected_farmsteads']=holdings
        for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),'clear',None))
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
