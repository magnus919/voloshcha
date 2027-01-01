"""Two original, public Polish regulations establishing historical local administrative changes."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-admin1934:'+k))
ROWS=[
('423','48','765','1934-05-28','1934-06-13','1934-06-15','§ 1–3','88eb770279f5351a2d01dd956314bbc0a37cd29f4e75c155e617c11e9470fcd4',
 'Rozporządzenie Rady Ministrów z dnia 28 maja 1934 r. o zmianie granic powiatów drohobyckiego i samborskiego w województwie lwowskiem.',
 'Z powiatu samborskiego w województwie lwowskiem wyłącza się gminę wiejską Wołoszcza i włącza się ją do powiatu drohobyckiego w temże województwie. | Rozporządzenie niniejsze wchodzi w życie z dniem 15 czerwca 1934 r.',
 {'administrative_change':'county boundary transfer','previous_county_as_written':'samborski','new_county_as_written':'drohobycki','province_as_written':'lwowskie','local_unit_as_written':'gmina wiejska Wołoszcza'},
 'Legal transfer of the rural commune from Sambor to Drohobych county, Lwów voivodeship, effective 15 June 1934. This is an administrative boundary change only, not a move by a person, a transfer of property, or a change in parish boundaries.'),
('542','64','1120','1934-07-14','1934-07-23','1934-08-01','§ 1 item 12; § 2','119324671a34bb4f627204ae9ff139705f8779c315f4f53042143310463c64cd',
 'Rozporządzenie Ministra Spraw Wewnętrznych z dnia 14 lipca 1934 r. o podziale powiatu drohobyckiego w województwie lwowskiem na gminy wiejskie.',
 '12) gminę Dobrowlany z siedzibą w Dobrowlanach; w skład tej gminy wchodzą następujące dotychczasowe gminy wiejskie: Hruszów, Dobrowlany, Litynia, Rolów, Tynów, Wola Jakubowa, Wróblowice, Wołoszcza. | Rozporządzenie niniejsze wchodzi w życie z dniem 1 sierpnia 1934 r.',
 {'administrative_change':'rural commune reorganization','new_commune_as_written':'Dobrowlany','commune_seat_as_written':'Dobrowlany','county_as_written':'drohobycki','province_as_written':'lwowskie','former_local_unit_as_written':'gmina wiejska Wołoszcza'},
 'Legal incorporation of the former Wołoszcza rural commune into the new collective rural commune Dobrowlany, seated in Dobrowlany, effective 1 August 1934. This is distinct from the June county boundary transfer. No resident, house, property, or ecclesiastical boundary change is inferred.')
]
def ingest(c):
 for pos,no,printed,issued,pub,effective,section,sha,title,raw,fields,note in ROWS:
  ref=f'Dziennik Ustaw 1934 Nr {no} poz. {pos} — Wołoszcza administrative change'
  url=f'https://eli.gov.pl/api/acts/DU/1934/{pos}/text/O/D19340{pos}.pdf'
  loc=f'Printed p. {printed}, {section}'
  sid,pg,rid,eid=[uid(pos+':'+k) for k in ('source','page','record','event')]
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,sha,'original','Latn','Official printed Dziennik Ustaw scan from Polish ELI; public legal act, exact local provisions visually verified.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,url+'#page=1',sha,'verified',1,'Single-page official PDF; hash identifies the complete one-page PDF. Local legal provisions only.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,'administrative_boundary_change',raw,'Latn','clear',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'administrative_boundary_change',effective,effective,'day','Gregorian','Wołoszcza','Voloshcha',None,rid))
  values={**fields,'legal_act_issued':issued,'publication_date':pub,'effective_date':effective,'official_metadata_url':f'https://eli.gov.pl/eli/DU/1934/{pos}/ogl','scope':'public historical administrative geography only'}
  for k,v in values.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON');ingest(c)
