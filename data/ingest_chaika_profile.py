"""Source-backed historical profile of Voloshcha-born Vasyl Chaika (issue #200)."""
import sqlite3, uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-chaika-profile:'+key))

VAS_BIRTH='a3d0309d-f339-5a2b-ac16-ec6d9f7ac7b8'
BEN_BIRTH='ccff867b-ae81-5149-95e4-93fddb3dd790'
BEN_DEATH='43df749e-9235-55ba-9680-c8194d778de7'
BOOK='https://kamenyar.info/wp-content/uploads/2026/02/Aleksandrovych-V.-Lazorak-B.-Skhidnytska-hromada-spadshchyna-davnikh-tserkov-ta-tserkovnoho-mystetstva.-Drohobych-KOLO-2025.-884-s._compressed-1.pdf'
MUSEUM='https://lvivskansen.org/archive/czerkva-sv-myhajla-zi-s-tysovecz-1863-r/'

def ingest(c):
    def obs(rid,role):
        rows=c.execute("SELECT DISTINCT id,person_id FROM observation WHERE source_record_id=? AND role=?",(rid,role)).fetchall()
        assert len(rows)==1,(rid,role,rows)
        return rows[0]
    vas_oid,vas=obs(VAS_BIRTH,'child')
    ben_oid,ben=obs(BEN_BIRTH,'child')
    assert vas!=ben
    for role in ('father','mother'):
        assert obs(VAS_BIRTH,role)[1]==obs(BEN_BIRTH,role)[1]
    assert obs(BEN_DEATH,'deceased')[1]==ben
    def field(rid,key,value,norm=None,verification='qualified',note=None):
        c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)",(rid,key,value,norm,verification,note))
    def append_note(rid,note):
        original=c.execute("SELECT notes FROM record WHERE id=?",(rid,)).fetchone()[0] or ''
        if note not in original:
            c.execute("UPDATE record SET notes=? WHERE id=?",(original+'\n\n'+note,rid))
    for pid,oid,aliases in [
        (vas,vas_oid,[('canonical_ukrainian','Василь Чайка','Cyrl','uk'),('latin_alias','Vasyl Chaika','Latn','uk'),('other_alias','Bazilius Czayka','Latn','la')]),
        (ben,ben_oid,[('canonical_ukrainian','Бенедикт Чайка','Cyrl','uk'),('latin_alias','Benedictus Czayka','Latn','la')])
    ]:
        for kind,name,script,lang in aliases:
            c.execute("INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)",(uid(pid+':'+kind),pid,oid,name,script,lang,kind,'proposed','Search name from the original given name and explicitly recorded father surname; later scholarly identification or death record supports the surname.'))
    # Original local marginal annotation. Year and document number legible; remaining
    # text interpreted by the scholarly authors, not claimed as independently deciphered.
    pg=c.execute("SELECT page_id FROM record WHERE id=?",(VAS_BIRTH,)).fetchone()[0]
    rid=uid('extract-1867');eid=uid('extract-1867-event');oid=uid('extract-1867-subject')
    note='The 1837 baptism entry has a later marginal annotation with the year 1867 and number 25 visible. Aleksandrovych and Lazorak (2025), printed p. 54 n. 140, identify it as a birth extract issued by priest Ivan Drymalyk at the painter’s request. Remaining handwriting is qualified. No exact date, marriage, relocation, or property transaction is established by the extract.'
    c.execute("INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)",(rid,pg,'right row 1, later birth-extract annotation','document_issuance','1867; N. 25 [remaining words uncertain]','Latn','qualified',note))
    c.execute("INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,'document_issuance','1867','1867','year','Gregorian (assumed)',None,None,None,rid))
    c.execute("INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)",(oid,rid,vas,'document_subject','Bazilius [associated birth entry]','Latn',None,'Annotation beneath his own birth entry; no new person.'))
    c.execute("INSERT OR IGNORE INTO event_participation VALUES(?,?,?)",(eid,oid,'document_subject'))
    field(rid,'document_number','25','25','clear')
    field(rid,'secondary_interpretation','Aleksandrovych and Lazorak (2025), printed p. 54 n. 140',BOOK+'#page=56','qualified',note)
    # Secondary museum record describes work of a documented local-born individual.
    # Its artwork date is not a Voloshcha residence or a Tysovets vital record.
    sid=uid('museum-source');page=uid('museum-page');rid2=uid('artwork-1889');eid2=uid('artwork-1889-event');oid2=uid('artwork-1889-subject')
    c.execute("INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)",(sid,'Lviv open-air museum — Church of St Michael from Tysovets','Official museum object attribution',MUSEUM,None,'other','Cyrl','Link and paraphrased historical facts only; no museum photography reproduced.'))
    c.execute("INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)",(page,sid,'Museum object page',MUSEUM,None,'verified',1,'Official museum description checked December 31, 2026.'))
    artnote='The Lviv open-air museum attributes the iconostasis of the 1863 St Michael church from Tysovets to Vasyl Chaika in 1889. Aleksandrovych and Lazorak (2025), printed p. 57 and p. 68, report an inscription naming Vasyl and Ivan Chaika together with Holovske. The museum page names Vasyl only. The extent of his woodcarving, the exact relocation date, and Ivan’s relationship are not assumed from the inscription.'
    c.execute("INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)",(rid2,page,'1889 iconostasis attribution','historical_artwork_attribution','Василь Чайка; 1889 [museum object attribution, paraphrased]','Cyrl','qualified',artnote))
    c.execute("INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)",(eid2,'historical_artwork_attribution','1889','1889','year','Gregorian (assumed)','Тисовець','Tysovets (artwork, not residence)',None,rid2))
    c.execute("INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)",(oid2,rid2,vas,'artist','Василь Чайка','Cyrl',None,'Named by official museum object description. Linked to Voloshcha baptism via published scholarly identification.'))
    c.execute("INSERT OR IGNORE INTO event_participation VALUES(?,?,?)",(eid2,oid2,'artist'))
    field(rid2,'independent_scholarly_identification','Aleksandrovych and Lazorak (2025), printed p. 51',BOOK+'#page=53','qualified','Identifies the child born and baptized 13 January 1837, house 96, parents Onufrius and Agnes.')
    field(rid2,'published_inscription_reading','Aleksandrovych and Lazorak (2025), printed p. 57',BOOK+'#page=59','qualified','Authors report a joint signature; no additional person identity created.')
    field(rid2,'photograph_reference','Aleksandrovych and Lazorak (2025), printed p. 68',BOOK+'#page=70','qualified','Published photo reference, not copied or directly inspected here.')
    append_note(VAS_BIRTH,'From house 96 to the Lviv museum: this child of church cantor Onufrius Czayka and Agnes Gabrysz is identified by Aleksandrovych and Lazorak (2025, p. 51) as the icon painter Vasyl Chaika. His own baptism entry contains a 1867 birth-extract annotation. The museum attributes the 1889 iconostasis of the church from Tysovets to him; the work can still be seen in the Lviv open-air museum. Separate dated evidence is on this profile.')
    field(VAS_BIRTH,'birth_extract_reference','1867 marginal extract annotation, printed folio 13',c.execute("SELECT canonical_url FROM page WHERE id=?",(pg,)).fetchone()[0])
    field(VAS_BIRTH,'scholarly_identification','Aleksandrovych and Lazorak (2025), printed p. 51',BOOK+'#page=53')
    field(VAS_BIRTH,'museum_artwork','Lviv open-air museum, Church of St Michael from Tysovets',MUSEUM)
    field(VAS_BIRTH,'godfather_secondary_reading','Іван Панянський',None,'qualified','Modern authors read the godfather as Ivan Paniansky; original atlas reading differs and remains qualified. No identity reconciliation based solely on this discrepancy.')
    # Conflicting marginal note for the brother: do not invent a second death.
    ben_pg=c.execute("SELECT page_id FROM record WHERE id=?",(BEN_BIRTH,)).fetchone()[0]
    rid3=uid('benedictus-marginal-death')
    conflict='The birth-margin note appears to read 25 7bris 849, but the final digits are qualified. The modern monograph (printed p. 54) gives July 25, 1849. The independently recorded certified death entry for the same house 96, exact father Onuphrius and age two records September 25, 1841, dysentery. In Latin month notation 7bris means September. Retain the qualified conflicting marginal note; no second death event.'
    c.execute("INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)",(rid3,ben_pg,'left row 1, marginal death annotation','historical_annotation_conflict','mort. [qualified] 25 7bris 849 [qualified]','Latn','qualified',conflict))
    c.execute("INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)",(rid3,BEN_DEATH,'parallel_register_entry',conflict))
    field(rid3,'death_annotation_literal','25 7bris 849 [qualified]',None,'uncertain',conflict)
    field(rid3,'secondary_reading','Aleksandrovych and Lazorak (2025), printed p. 54',BOOK+'#page=56','qualified','Modern published interpretation conflicts with the independently dated death entry.')
    append_note(BEN_BIRTH,'This child of Onuphrius Czayka and Agnes Gabrysz was the brother of painter Vasyl Chaika. A later marginal death annotation and the modern monograph disagree with the certified Voloshcha death entry, which gives September 25, 1841, aged two, at house 96. The certified death is the canonical dated event; the opposing reading is retained alongside it.')
    field(BEN_BIRTH,'death_annotation_conflict','Marginal note, qualified: 25 7bris 849',None,'uncertain',conflict)
    append_note(BEN_DEATH,conflict)
    assert not c.execute('PRAGMA foreign_key_check').fetchall()

if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        ingest(c)
