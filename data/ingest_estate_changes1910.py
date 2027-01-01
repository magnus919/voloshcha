"""Three local historical estate snapshots from the official 1910 supplement.

Source-only records. No personal profiles, households or house numbers are
created from these post-1906 rows. The published period and end reference
date are not exact transaction dates.
"""
import sqlite3
import uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
REF="1910 official landholding supplement — Wołoszcza estates"
URL="https://mtg-malopolska.org.pl/images/skany/spis_tabularny_djvu/spis_tabularny.djvu"
TITLE="Krajowe Biuro Statystyczne przy Wydziale Krajowym, Skorowidz dóbr tabularnych w Galicyi z W. Ks. Krakowskiem. Dodatek (Lwów: Wydział Krajowy, 1910)"
ROWS=(
    ("707","Wołoszcza","Voloshcha (registered estate)","Diamantstein Józef","Siemieński-Lewicki hr. Stanisław"),
    ("710","Wołoszcza, Zady","Voloshcha, Zady (registered estate)","Jarzymowski Józef","Diamantstein Józef"),
    ("708","Wołoszcza, Zapotok","Voloshcha, Zapotok (registered estate)","Diamantstein Józef","Siemieński-Lewicki hr. Stanisław"),
)
def uid(key): return str(uuid.uuid5(uuid.NAMESPACE_URL,"voloshcha-estate-changes-1910:"+key))
def ingest(c):
    sid,pg=uid("source"),uid("page17")
    c.execute("INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)",(
       sid,REF,TITLE,URL,"baf8c1aa155353d235a886fd43e9277a9434bcaf811cdd6a7b9d91cfcda43b9f","original","Latn",
       "Public Małopolskie Towarzystwo Genealogiczne original DjVu facsimile, 42 images; title, preface, section heading and local printed rows visually verified. No scan reproduced."))
    c.execute("INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)",(
       pg,sid,"Printed p. 15, DjVu image 17",URL,"f8cc0ddcad92973578208ec8314e887c4932279cfca19825956608beeff64fc5","verified",3,
       "Three consecutive local estate rows under the section covering changes 1 January 1904 to 31 December 1908. Render hash of original DjVu image."))
    for register,place,normalized,old,new in ROWS:
        rid,eid=uid(register+":record"),uid(register+":event")
        note=("The official supplement records changed registered holders over 1 January 1904–31 December 1908. "
              "The former holder is usually the one in the 1905 register, even if multiple transactions occurred; the new holder is the end-of-1908 position. "
              "31 December 1908 is the section reference date, not the date of a transfer. No intervening owner, deed date, parcel geometry, modern address, household or family link is inferred. "
              "Register number is corroborated by the earlier 1905 register, not printed in this row. Historical named holder strings preserved as public source text, no individual profile inferred.")
        locator=f"{place} — 1904–1908 registered holder change"
        raw=f"{place} | {old} | {new}"
        c.execute("INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)",(rid,pg,locator,"estate_directory",raw,"Latn","clear",note))
        c.execute("INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,"estate_directory","od 1 stycznia 1904 do 31 grudnia 1908","1908-12-31","day","Gregorian",place,normalized,None,rid))
        fields={"scope":"registered tabular property, source-only historical directory entry",
                "publication_year":"1910","report_window_start":"1904-01-01","report_window_end":"1908-12-31",
                "reference_date_not_transaction_date":"1908-12-31","exact_transfer_date":"not stated",
                "former_holder_as_written":old,"new_holder_as_written":new,
                "earlier_1905_register_number":register,
                "register_number_source":"1905 official landholding register, printed pp. 174–175",
                "earlier_register_citation":"https://sbc.org.pl/Content/2718/PDF/2718.pdf#page=176",
                "preface_citation":URL,"preface_locator":"DjVu image 2","section_heading_citation":URL,"section_heading_locator":"DjVu image 3",
                "preface_render_sha256":"b1eb737a97bd3248dad6d6c3717e2f7269b6c804751f459c4b0f2802b08fca08",
                "section_heading_render_sha256":"40055b7a803ea96960d9b9310b85f0827225483c3c694d87ca78f8278e38f63c"}
        for k,v in fields.items():c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)",(rid,k,v,v,"clear",None))
        assert not c.execute("SELECT 1 FROM observation WHERE source_record_id=?",(rid,)).fetchone()
    assert not c.execute("PRAGMA foreign_key_check").fetchall()
if __name__=="__main__":
    with sqlite3.connect(BASE/"voloshcha.sqlite") as c:
        c.execute("PRAGMA foreign_keys=ON");ingest(c)
