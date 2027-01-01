"""Bounded visual reread of three death ages and two birth-register annotations."""
import sqlite3, pathlib, uuid
BASE=pathlib.Path(__file__).parent
MARIA='727b3c20-b121-58b4-8209-102b4449a04d'
CATH='dcf7a20f-b9bd-52d5-be18-e8107aab2773'
JUL='81d0f12a-9156-59b3-8bd6-7bc645d731ab'
BIRTH='cbb5e67f-0b19-532d-b0e1-e3c327eb6696'
MARIA_B='804d34ad-ca57-5a4e-8fa7-d96e909065f5'
BAD_EVENT='5049c254-5b77-53f2-9eeb-90757a76aad6'
GOOD_EVENT='424709db-9dad-5eb1-b5b0-a751d87f1aad'
ANNOT=str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha:6360:8943:left row 3:reviewed death annotation'))
AGE=[(MARIA,'6 7/12 annor.','6 4/12 annor.'),(CATH,'4/12 annor. [?]','4 1/2 annor.'),(JUL,'1 9/12 annor. [?]','1 9/12 annor.')]
AGE_NOTE='Visually reread TsDIAL 201/4a/956, image 4719, printed page 29; written fractional age, not calculated age.'
JUL_NOTE='One date written; baptism date not separately stated. Death +7/2 1889; visually verified in original, agrees with certified death register image 4719 right row 8. Marginal note appears to refer to Andreas born 1 May 1887, cf. loose signed letter on facing page; exact wording qualified.'
MARIA_NOTE='Margin 6/1 888 [reading qualified] without clear cross; date meaning not normalized. Earlier transcription read 883. The 6 Jan 1889 death copy names a Maria, daughter of Joannes Pinczak at h172 aged 6 4/12, but no identity or date equivalence is asserted here.'
LINK_NOTE='Original birth register TsDIAL 201/4a/6360 image 8943 left row 3, printed page 242, bears +7/2 1889; agrees with the certified death register 956 image 4719 right row 8. The previous transcription of the annotation as +7/12 1889 created a derivative event (5049c254-5b77-53f2-9eeb-90757a76aad6); it is corrected and represented as a source comparison for the existing death event, not a second death.'
def apply(c):
    c.execute('PRAGMA foreign_keys=ON')
    for rid,old,new in AGE:
        row=c.execute("SELECT value_as_written FROM record_field WHERE record_id=? AND field_key='age'",(rid,)).fetchone()
        assert row and row[0] in (old,new),(rid,row)
        t=c.execute('SELECT exact_transcription FROM record WHERE id=?',(rid,)).fetchone()[0]
        assert ('age: '+old+' |') in t or ('age: '+new+' |') in t,(rid,t)
        c.execute('UPDATE record SET exact_transcription=? WHERE id=?',(t.replace('age: '+old+' |','age: '+new+' |'),rid))
        c.execute("UPDATE record_field SET value_as_written=?,verification='clear',notes=? WHERE record_id=? AND field_key='age'",(new,AGE_NOTE,rid))
        o=c.execute("SELECT id,age_literal FROM observation WHERE source_record_id=? AND role='deceased'",(rid,)).fetchall()
        assert len(o)==1 and o[0][1] in (old,new),(rid,o)
        c.execute('UPDATE observation SET age_literal=? WHERE id=?',(new,o[0][0]))
    for rid,note in [(BIRTH,JUL_NOTE),(MARIA_B,MARIA_NOTE)]:
        assert c.execute('SELECT 1 FROM record WHERE id=?',(rid,)).fetchone()
        c.execute('UPDATE record SET notes=? WHERE id=?',(note,rid))
    pg=c.execute('SELECT page_id FROM record WHERE id=?',(BIRTH,)).fetchone()[0]
    assert c.execute('SELECT source_record_id,date_normalized,event_type FROM event WHERE id=?',(GOOD_EVENT,)).fetchone()==(JUL,'1889-02-07','death')
    if bad:=c.execute('SELECT source_record_id,date_normalized,event_type FROM event WHERE id=?',(BAD_EVENT,)).fetchone():
        assert bad==(BIRTH,'1889-12-07','death'),bad
        assert c.execute('SELECT observation_id,role FROM event_participation WHERE event_id=?',(BAD_EVENT,)).fetchall()==[('7ed1dc9a-cd13-5f30-b1ac-b954df049a8e','deceased')]
        assert not c.execute('SELECT 1 FROM relationship_assertion WHERE event_id=?',(BAD_EVENT,)).fetchone()
        assert not c.execute('SELECT 1 FROM house_number_observation WHERE event_id=?',(BAD_EVENT,)).fetchone()
        c.execute('DELETE FROM event_participation WHERE event_id=?',(BAD_EVENT,))
        c.execute('DELETE FROM event WHERE id=?',(BAD_EVENT,))
    c.execute("INSERT OR REPLACE INTO record_field VALUES(?,?,?,?,?,?)",(BIRTH,'death_annotation_literal','+7/2 1889','1889-02-07','clear',LINK_NOTE))
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(ANNOT,pg,'left row 3 death annotation','death_annotation','Julianna; +7/2 1889','Latn','clear',LINK_NOTE))
    for k,v,n in [('date_literal','+7/2 1889','1889-02-07'),('child','Julianna',None),('birth_record_reference','left row 3',BIRTH)]:
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(ANNOT,k,v,n,'clear',None))
    c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(ANNOT,JUL,'parallel_register_entry',LINK_NOTE))
    assert not c.execute('PRAGMA foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:apply(c)
