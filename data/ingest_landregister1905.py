"""1905 official landholding directory, exact estate snapshot of 31 December 1903."""
import sqlite3, uuid
from pathlib import Path
from decimal import Decimal
BASE=Path(__file__).resolve().parent
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-landregister1905:'+key))
def ingest(c):
    sid=uid('source')
    url='https://sbc.org.pl/Content/2718/PDF/2718.pdf'
    title='Krajowe Biuro Statystyczne przy Wydziale Krajowym, Skorowidz dóbr tabularnych w Galicyi z W. Ks. Krakowskiem. Na podstawie najnowszych materyałów urzędowych (Kraków: nakładem Wydziału Krajowego; drukarnia Uniwersytetu Jagiellońskiego pod zarządem Józefa Filipowskiego, 1905)'
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,'1905 official landholding register — Wołoszcza estates',title,url,'3b65a49542b2f1fb4006d50e40c420ab164e5d507b37cf706bd824c1baaafcab','original','Latn','Silesian Digital Library original scan, title PDF 1 and preface PDF 3 visually verified. Exact reference date 31 December 1903 for main table. Official data from surveyors, tax offices and courts.'))
    for pdf,printed,sha in [(176,174,'d861f8f6c0da2a31144ebfd67d73587bedb7fb13bf555386f52828afdddbd7fd'),(177,175,'77162bfeb9d262cf6295c0f20a6839b7979ff292bca0cb1f540034a6cce63448')]:
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:'+str(pdf)),sid,f'Printed p. {printed}; PDF page {pdf}',url+f'#page={pdf}',sha,'verified',3,'Three consecutive local tabular estates; right-hand page continues each row. Exact court register numbers, not house designations.'))
    known='d7da88ff-9c4f-5d07-b509-e3fb2ce97624'
    new=uid('Jozef-Jarzymowski')
    assert c.execute('SELECT 1 FROM person WHERE id=?',(known,)).fetchone()
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(new,'2026-12-31T00:00:00Z','provisional'))
    items=[
      ('707','Wołoszcza','Voloshcha (registered estate)','Diamantstein Józef',known,{'role':'79|37|40','łąki':'1025|55|6','ogrody':'10|41|29','pastwiska':'30|30|48','połoniny':'—','lasy':'248|89|9','jeziora, moczary i stawy':'—|25|97','grunta podbudowlane':'1|42|42','nieurodzajne':'—|8|81','inne od podatku wolne':'2|90|90'},'1399|21|42','1119|65 [qualified]','30|20 [qualified]'),
      ('710','Wołoszcza, Zady','Voloshcha, Zady (registered estate)','Jarzymowski Józef',new,{'role':'44|94|38','łąki':'812|66|19','ogrody':'—|16|47','pastwiska':'9|50|87','połoniny':'—','lasy':'17|83|29','jeziora, moczary i stawy':'—','grunta podbudowlane':'—|36|94','nieurodzajne':'—','inne od podatku wolne':'—'},'885|48|14','440|77 [qualified]','6|40 [qualified]'),
      ('708','Wołoszcza, Zapotok','Voloshcha, Zapotok (registered estate)','Diamantstein Józef',known,{'role':'—','łąki':'21|88|9','ogrody':'—','pastwiska':'—','połoniny':'—','lasy':'—','jeziora, moczary i stawy':'—','grunta podbudowlane':'—','nieurodzajne':'—','inne od podatku wolne':'—'},'21|88|9','pod. Wołoszcza lh. 707 [qualified]','included in combined tax note [qualified]')]
    keys=['arable','meadow','garden','pasture','alpine_pasture','forest','water_marsh','building_land','unproductive','other_tax_exempt']
    def converted(lit):
        if lit=='—': return None
        a,b,d=lit.split('|')
        return Decimal(0 if a=='—' else a)+Decimal(b)/100+Decimal(d)/10000
    def row(num,label,loc,key,page,raw,note,fields,confidence='clear'):
        rid=uid(num+':'+key+':record');eid=uid(num+':'+key+':event')
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,uid('page:'+str(page)),label+' — '+key,'estate_directory',raw,'Latn',confidence,note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'estate_directory','31 grudnia 1903 r.','1903-12-31','day','Gregorian',label,loc,None,rid))
        for k,v in fields.items():
            literal=str(v[0]) if isinstance(v,tuple) else str(v);norm=str(v[1]) if isinstance(v,tuple) and v[1] is not None else (None if isinstance(v,tuple) else literal)
            status='qualified' if isinstance(v,tuple) and len(v)==3 else 'clear'
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,literal,norm,status,'Faded print; verify against another original copy.' if status=='qualified' else None))
        return rid,eid
    for num,label,loc,owner,pid,categories,total,landtax,housetax in items:
        raw=label+' | '+owner+' | Łąka 9·5 | Dobrowlany 9·2 | ł. i gr. loco | Sambor | Łąka'
        common={'estate_name_as_written':label,'publication_year':1905,'snapshot_date':'1903-12-31','scope':'registered tabular estate, not whole municipality','court_register_number':num,'court':'Sambor','preface_citation':url+'#page=3'}
        note='Official main register corrected by courts through 31 December 1903; printed in 1905. This is one of three separate tabular estate holdings in the locality. The 1904 Bigo gazetteer reported a differently scoped holder; no title transfer date or precise boundaries established. The facing page identifies the court register and area.'
        r,e=row(num,label,loc,'registered owner',176,raw,note,{**common,'owner_as_written':owner,'post_office':'Łąka','post_distance_km':'9.5','telegraph_office':'Dobrowlany','telegraph_distance_km':'9.2','parishes_as_written':'ł. i gr. loco','district':'Sambor','court_notary_tax_office':'Łąka','continuation_citation':url+'#page=177'})
        oid=uid(num+':owner')
        context='Exact name and specific locality match the 1897 gazetteer and earlier school records; same owner appears for two distinct registered estates.' if pid==known else 'New named holder of Zady as of 31 December 1903. No prior identity or kinship established.'
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,'estate_holder',owner,'Latn',None,context))
        actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
        for name,script,lang,kind,status in [(owner,'Latn','pl','as_written','observed')]+([('Józef Jarzymowski','Latn','pl','latin_alias','proposed'),('Юзеф Яжимовський','Cyrl','uk','canonical_ukrainian','proposed')] if pid==new else []):
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(num+':'+kind),actual,oid,name,script,lang,kind,status,context))
        c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,'estate_holder'))
        fields={**common,'owner_row_citation':url+'#page=176','units':'ha | a | square metres','land_tax_as_written':(landtax,None,'qualified'),'building_tax_as_written':(housetax,None,'qualified')}
        for k,(literal,area) in zip(keys,categories.items()):
            fields[k+'_area']=(area,str(converted(area)) if converted(area) is not None else None)
        fields['area_total']=(total,str(converted(total)))
        assert sum((converted(v) or Decimal(0) for v in categories.values()),Decimal(0))==converted(total)
        right='Sambor '+num+' | '+' | '.join(k+' '+v for k,v in categories.items())+' | razem '+total+' | podatek gruntowy '+landtax+' | dom.-klas. '+housetax
        row(num,label,loc,'land use and taxation',177,right,'Facing continuation of the same tabular property on printed p. 174. All area subtotals reconcile exactly to the printed total. Court register number is an archival finding key, not a house number. Tax print is faint; readings are explicitly qualified. Zapotok has a shared-tax note rather than independently stated taxes. No geometry or household roster was supplied.',fields,'qualified')
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
