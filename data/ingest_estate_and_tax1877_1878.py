"""Original 1877–78 fiscal notices and 1878 electoral register, local excerpts only."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-public-estate-tax-1877-78:'+k))
def ingest(c):
 def page(key,ref,title,url,sha,n,psha):
  sid=uid(key+':source');pg=uid(key+':page');citation=url+f'#page={n}'
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,sha,'original','Latn','Original Jagiellonian Digital Library scan; masthead, heading and precise local rows visually checked.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Printed p. {n}',citation,psha,'verified',1,'Local row excerpts only; other geographic entries not indexed.'))
  return pg
 def row(key,pg,loc,raw,typ,date,place,norm,note,fields):
  rid=uid(key+':record');eid=uid(key+':event')
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,typ,raw,'Latn','clear',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,date,date,'day','Gregorian',place,norm,None,rid))
  for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),'clear',None))
  return rid,eid
 for key,date,pub,no,pn,ref,content_id,sha,psha,n,amount,auction,start,end_options in [
 ('tax1877','1877-11-13','1877-11-20',295,7,'L.15653',13556,'c01996d0643cc7c26a0e08ad3842dca80787a5a679e6cb67709e9943e7590256','87ff7e7320a884aee81c5a9647c5abba12c84fa110121079ee673b00039cd31d',4,61,'1877-11-29','1878-01-01','1878-12-31 or 1879-12-31 or 1880-12-31'),
 ('tax1878','1878-10-01','1878-10-12',252,8,'L.13497',17787,'87e6e18b8abc8216b0634b9abb0213a913c3519d92f538a2df44b4803516c503','4edb164da17714e95be4cac7ba6fabe9cfbd616b54e7b9a765c18405427aef98',3,66,'1878-10-28','1879-01-01','1879-12-31 or 1880-12-31 or 1881-12-31')]:
  year=date[:4];url=f'https://jbc.bj.uj.edu.pl/Content/{content_id}/PDF/DIGCZAS002001_{year}_{no}.pdf'
  pg=page(key,f'Gazeta Lwowska {year} nr.{no} — fiscal auction notice',f'Gazeta Lwowska, {pub}, no. {no}, p. {pn}, fiscal notice {ref}',url,sha,pn,psha)
  row(key,pg,f'Sambor fiscal notice {ref}, row {n}',f'{n} | Wołoszcza | III. | od mięsa {amount} złr. — ct. | od wina —','fiscal_auction_notice',date,'Wołoszcza','Voloshcha fiscal district','Annual starting price for leasing the meat consumption tax collection right in the Voloshcha fiscal district, in Austrian florins. No actual award, revenue, lessee or household. Alternative lease end dates were offered, not confirmed. Do not compare mechanically with later crowns or the combined Łąka-Wołoszcza district.',{'notice_reference':ref,'list_position':n,'tariff_class':'III','tax_as_written':'od mięsa','starting_bid_florins':amount,'starting_bid_cents':'0','deposit_percent':'10','auction_scheduled':auction,'proposed_lease_start':start,'proposed_lease_end_options':end_options,'publication_date':pub,'notice_signed_date':date,'scope':'Voloshcha fiscal district, not person or house'})
 pg=page('roll1878','Gazeta Lwowska 1878 nr.271 — Sambor electoral list','Gazeta Lwowska, 5 November 1878, no. 271, p. 9, official list L.8182/pr, notice 2 November 1878','https://jbc.bj.uj.edu.pl/Content/17806/PDF/DIGCZAS002001_1878_271.pdf','289a41f7b76e275aab8a49faac41946f6c9f6087883e6ee6d04649cba973c8aa',9,'10e485d0640c8aab4809a37c63c5836a07bed6e198d989df62dace65e6f2bf90')
 common='Official list of landholders associated with properties qualifying the large-property electoral district of Sambor for a supplemental election. Entries attest electoral/property association, not an actual vote, exclusive ownership, kinship, share, or transfer date. Notice signed 2 November 1878; issue published 5 November.'
 rz,ez=row('roll1878:zady',pg,'Sambor electoral list, Brückmann group — Majnicz i Zady','Brückmann Artur, Helena z Brückmannów Richterowa i małoletni Albert, Marya i Karolina Brückmannowie | Majnicz i Zady','landholding_voter_roll','1878-11-02','Majnicz i Zady','Zady (shared listed property group)',common+' The group is named collectively, not individually allocated between Majnicz and Zady. Albert, Marya and Karolina are explicitly described as minors; do not infer independent voting rights or sibling/parent relationships.',{'notice_reference':'L.8182/pr','publication_date':'1878-11-05','qualifying_properties_as_written':'Majnicz i Zady','minor_members_as_written':'Albert, Marya i Karolina Brückmannowie','scope':'group property association, not individual allocation'})
 rd,ed=row('roll1878:voloshcha',pg,'Sambor electoral list, Diamantstein Józef — Wołoszcza','Diamantstein Józef | Wołoszcza, Łąka czyli Łuka czyli Foroszcza, adwokacya Łąka, Bilina wielka, i Dorożów','landholding_voter_roll','1878-11-02','Wołoszcza','Voloshcha (listed qualifying estate)',common,{'notice_reference':'L.8182/pr','publication_date':'1878-11-05','qualifying_properties_as_written':'Wołoszcza, Łąka czyli Łuka czyli Foroszcza, adwokacya Łąka, Bilina wielka, i Dorożów'})
 def person(key,r,e,literal,alias,cyrl,pid=None,age=None,note=''):
  if pid is None:
   pid=uid(key+':person');c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,?)',(pid,'1878-11-02','provisional',None))
  else: assert c.execute('SELECT 1 FROM person WHERE id=?',(pid,)).fetchone()
  oid=uid(key+':obs');c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,'landholding_voter',literal,'Latn',age,note))
  actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
  for n,sc,lang,kind,verification in [(literal,'Latn','pl','as_written','observed'),(alias,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(key+':'+kind),actual,oid,n,sc,lang,kind,verification,note))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,'landholding_voter'))
 person('di',rd,ed,'Diamantstein Józef','Józef Diamantstein','Йосип Діамантштайн','d7da88ff-9c4f-5d07-b509-e3fb2ce97624',note='Same exact name and specific Voloshcha estate in 1877–80 school records, 1897 directory and 1903 landholding register.')
 person('al',rz,ez,'Albert [Brückmannowie]','Albert Brückmann','Альберт Брюкман','b98d311e-9af5-58a5-a206-97444b2107d2','małoletni','Same exact name and Zady estate association as documented 1887 Zady heir and 1897 estate holder. 1878 explicitly minor, no independent right to vote inferred. Bracketed surname from collective wording.')
 person('ar',rz,ez,'Brückmann Artur','Artur Brückmann','Артур Брюкман',note='Listed in group. Possible match to 1892 parish benefactor of same name, estate name there is uncertain; separate provisional identity pending corroboration.')
 person('he',rz,ez,'Helena z Brückmannów Richterowa','Helena Brückmann','Гелена Брюкман',note='Maiden surname explicit; married surname Richterowa, group entry does not state relationship to other listed members.')
 person('ma',rz,ez,'Marya [Brückmannowie]','Marya Brückmann','Марія Брюкман',age='małoletni',note='Minor explicitly listed; surname bracketed from collective wording. No inferred parents or sibling relationships.')
 person('ka',rz,ez,'Karolina Brückmannowie','Karolina Brückmann','Кароліна Брюкман',age='małoletni',note='Minor explicitly listed; surname collective plural as written. No inferred parents or sibling relationships.')
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON');ingest(c)
