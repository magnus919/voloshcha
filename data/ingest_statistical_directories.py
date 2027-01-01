"""Original 1868, 1872 and 1877 directories: local rows, scope and provenance."""
import sqlite3
import uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
KATARZYNA = "d9a7b2eb-8edc-529e-b2a4-66430135ec16"
POLONA1868 = "https://polona.pl/item/skorowidz-wszystkich-miejscowosci-poloznych-w-krolestwie-galicyi-i-lodomeryi-jakotez-w,OTI4ODY1OTI/"
POLONA1877 = "https://polona.pl/item/najnowszy-skorowidz-pocztowy-wszystkich-miejscowosci-w-krolestwie-galicyi-w-wielkim,MTE4NDY1NTY0/"
ONB1872 = "https://api.onb.ac.at/iiif/presentation/v3/manifest/108B9697"
ONB_ROW = "https://api.onb.ac.at/iiif/image/v3/108B9697/uk4nGb4nbmPz4xau/full/max/0/default.jpg"

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "voloshcha-statistical-directories:" + key))

def ingest(c):
    def source(key, ref, title, url, rights):
        c.execute("INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)", (
            uid(key+":source"), ref, title, url, None, "original", "Latn", rights))

    def page(key, part, locator, url, sha, count, notes):
        pg=uid(key+":page:"+part)
        c.execute("INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)", (
            pg, uid(key+":source"), locator, url, sha, "verified", count, notes))
        return pg

    def row(key, pg, locator, kind, date, place, normalized, raw, note, fields):
        rid, eid = uid(key+":record"), uid(key+":event")
        c.execute("INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)", (
            rid, pg, locator, kind, raw, "Latn", "clear", note))
        c.execute("INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)", (
            eid, kind, date, date, "year", "Gregorian", place, normalized, None, rid))
        for k,v in fields.items():
            literal,normalized_value,status,comment = v if isinstance(v,tuple) else (str(v),str(v),"clear",None)
            c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)", (
                rid,k,literal,normalized_value,status,comment))
        return rid,eid

    def named_holder(key,rid,eid,raw,context):
        assert c.execute("SELECT 1 FROM person WHERE id=?", (KATARZYNA,)).fetchone()
        oid=uid(key+":owner")
        c.execute("INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)", (
            oid,rid,KATARZYNA,"estate_holder",raw,"Latn",None,context))
        actual=c.execute("SELECT person_id FROM observation WHERE id=?",(oid,)).fetchone()[0]
        c.execute("INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)",(
            uid(key+":as-written"),actual,oid,raw,"Latn","pl","as_written","observed",context))
        c.execute("INSERT OR IGNORE INTO event_participation VALUES(?,?,?)",(eid,oid,"estate_holder"))

    land={"units":"Lower Austrian morgs",
          "arable_larger_property":154,"arable_smaller_property":487,
          "meadow_garden_larger_property":3537,"meadow_garden_smaller_property":1642,
          "pasture_larger_property":36,"pasture_smaller_property":573,
          "forest_larger_property":510}
    assert sum(v for v in land.values() if isinstance(v,int))==6939
    source("1868","1868 Lwów government statistical directory — Wołoszcza cadastral commune",
           "Skorowidz wszystkich miejscowości położonych w Królestwie Galicyi i Lodomeryi wraz z Wielkiem Księstwem Krakowskiem (Lwów: Ces. Król. galicyjska drukarnia rządowa, 1868), National Library of Poland 188.779",
           POLONA1868+"4/", "Original public National Library of Poland scan through Polona/Commons GLAM. Original title, preface, facing rows and hamlet cross-reference visually verified; no scans reproduced.")
    pg=page("1868","246","Printed p. 246; Polona scan 253",POLONA1868+"253/",
            "fef26c6a24107ff4ea72ce255d07a48c32ea89c5ffd8e338ed200875323a8283",1,
            "Left side of the same printed locality row continued on p. 247.")
    common={"scope":"Voloshcha cadastral commune including its hamlets",
            "preface_citation":POLONA1868+"6/",
            "preface_sha256":"493265d2916452b1d3dba5005d479d7b5f325d8672cf6a6f6976d71d4a1f1952"}
    row("1868:administration",pg,"Wołoszcza — locality and administration","estate_directory","1868",
        "Wołoszcza","Voloshcha cadastral commune","Wołoszcza | wieś | Sambor | Bronica | loco | loco",
        "Original April 1868 preface says full rows describe separate cadastral communes; hamlets receive cross-references only. Both Roman and Greek Catholic parishes local. The red handwritten marginal numeral is not interpreted as a house number.",
        {**common,"district_office":"Sambor","post_office":"Bronica","roman_catholic_parish":"loco","greek_catholic_parish":"loco","continuation_citation":POLONA1868+"254/"})
    pg=page("1868","247","Printed p. 247; Polona scan 254",POLONA1868+"254/",
            "ab601caccb39b66980b917e4f661f174c1d16ab82a2baa0324d86c6658831ea7",2,
            "Facing continuation of Wołoszcza locality row; columns distinguish 1857 population and cadastral land/owner.")
    r,e=row("1868:land",pg,"Wołoszcza — registered holder and cadastral land","estate_directory","1868",
        "Wołoszcza","Voloshcha cadastral commune","154 | 487 | 3537 | 1642 | 36 | 573 | 510 | . | 6939 | Katarzyna Brückmann",
        "Registered owner is named in the 1868 publication, not in the 1857 enumeration. Larger/smaller property land figures are cadastral commune measures, not a single estate parcel or household. The 1872 directory repeats the exact land figures, likely derived from the same official data. No transfer date or independent survey inferred.",
        {**common,**land,"forest_smaller_property":(".",None,"blank","A printed dot, not silently converted to zero."),
         "land_total_as_printed":6939,"owner_as_written":"Katarzyna Brückmann","locality_row_citation":POLONA1868+"253/"})
    named_holder("1868",r,e,"Katarzyna Brückmann",
        "Same exact given name, surname and local estate as independent 1872 official electoral list and 1890 landholding directory. No kinship or uninterrupted tenure inferred; surname-only 1868 Przemyśl entry remains distinct.")
    row("1868:population",pg,"Wołoszcza — 1857 population column","population_census","1857",
        "Wołoszcza","Voloshcha cadastral commune","1351",
        "The heading explicitly cites the enumeration of 1857. This is the 1868 publication's derivative report, not a new 1868 census. The preface establishes cadastral-commune scope, including hamlets.",
        {**common,"publication_year":1868,"population_present":1351,"source_independence":"derivative of 1857 enumeration"})
    pg=page("1868","254","Printed p. 254; Polona scan 261",POLONA1868+"261/",
        "c12f6435120d325c4976f663c4adacaf8e710abb934fc8757037daa318da71e3",1,
        "Original hamlet cross-reference; facing numerical columns blank.")
    row("1868:zady",pg,"Zady — hamlet cross-reference","estate_directory","1868","Zady","Zady (hamlet of Voloshcha)",
        "Zady, przysiołek do Wołoszczy",
        "The government directory explicitly designates Zady a hamlet of Wołoszcza. The facing p. 255 numerical row is blank, as the preface explains for places not separate cadastral communes. No separate population, survey or holder inferred.",
        {**common,"locality_type":"przysiołek","parent_locality_as_written":"Wołoszczy","facing_page_citation":POLONA1868+"262/",
         "facing_page_sha256":"f1f51b85ca371d98c2b285d9d93dd7ff3fc5ff374afb35404bdc0833a40f2116"})

    source("1872","1872 Orzechowski statistical-topographical directory — Wołoszcza and Zady",
        "Konrad Oksza Orzechowski, Przewodnik statystyczno topograficzny i skorowidz obejmujący wszystkie miejscowości z przysiółkami w Królestwie Galicyi W.X. Krakowskiem i X. Bukowinie, według najświeższych wskazówek urzędowych (Kraków, 1872), Austrian National Library",
        ONB1872,"Austrian National Library original, digital images NoC-NC; source citation only, no reproduction. Title canvas 5, preface/key canvas 8 and source row canvas 100 visually verified.")
    pg=page("1872","92","Printed p. 92; IIIF canvas 100",ONB_ROW,
        "8a129e6b24a03d66268e8b9656ae1a9397b0e898397b42340c5aa0c0e284003f",2,
        "Single local row including Zady, divided into distinct reported owner/land and historical population observations.")
    common72={"scope":"combined village including Zady","publication_year":1872,
        "source_manifest":ONB1872,"manifest_sha256":"d9fdd42a5dd579c0df2b232348295d0df364c900d62e3e388496e5e50d38f351"}
    r,e=row("1872:land",pg,"Wołoszcza z Zadami — registered holder and land","estate_directory","1872",
        "Wołoszcza z Zadami","Voloshcha and Zady",
        "Wołoszcza z Zadami w. | Sambor | Sambor | Sambor | Łąka | Łąka | Wołoszcza ł. g. | Drohobycz | 154 | 487 | 3537 | 1642 | 36 | 573 | 510 | [blank] | Katarzyna br. Brückmann",
        "The current directory identifies the combined locality and registered holder. Land numbers repeat the 1868 cadastral figures exactly; not evidence of a new independent survey. The preface warns cadastral work remained unresolved for some localities. The smaller-property forest field is blank, not silently converted to zero.",
        {**common72,**land,"forest_smaller_property":("",None,"blank",None),"known_area_sum_derived":6939,
         "district_office_tax_council":"Sambor","financial_district_directorate":"Sambor","district_court":"Sambor",
         "local_court":"Łąka","notary_office":"Łąka","parishes_as_written":"Wołoszcza ł. g.","post_office":"Drohobycz",
         "owner_as_written":"Katarzyna br. Brückmann"})
    named_holder("1872",r,e,"Katarzyna br. Brückmann",
        "Same exact name, title, year and locality as the independently published 1872 electoral list, and exact estate holder in Pilat 1890. No kinship, death or transfer date inferred.")
    row("1872:population",pg,"Wołoszcza z Zadami — 1870 population column","population_census","1870",
        "Wołoszcza z Zadami","Voloshcha and Zady","1610",
        "The 1872 directory prints 1610 under its 1870 population heading. This equals the 1869 gazetteer's separate municipality (1553) and estate (57) totals combined; likely the same underlying enumeration rather than a new independent headcount. Preserve the exact heading and source; do not add to the components.",
        {**common72,"population_present":1610,"source_independence":"derivative compilation; matches combined 1869 municipality and estate"})

    source("1877","1877 Stupnicki postal directory — Wołoszcza and Zady",
        "Hipolit Stupnicki, Najnowszy skorowidz pocztowy wszystkich miejscowości w królestwie Galicyi, w wielkim księztwie krakowskiem i w księztwie bukowińskiem (Lwów: I. Związkowa Drukarnia, 1877), National Library of Poland 489.846",
        POLONA1877+"164/","Original National Library of Poland scans through Polona/Commons GLAM. Local entry and hamlet cross-reference visually verified; no scans reproduced.")
    pg=page("1877","161","Printed p. 161; Polona scan 164",POLONA1877+"164/",
        "33f2b2669798c7b5bc1c7a374141d3babc75e39400d331a53ce01b11c42e1db7",1,"First printed row.")
    row("1877:directory",pg,"Wołoszcza z Zadami — postal directory","estate_directory","1877",
        "Wołoszcza z Zadami","Voloshcha and Zady","Wołoszcza z Zadami w. | Sambor | loco r. k. i g. k. | Łąka | 8·6 | Brückmann br. spadk.",
        "The listed owner is the unnamed heirs of Baron Brückmann. This is a collective description, not a named person's identity; no deceased individual, inheritance date or transfer is inferred. Both parishes local; Łąka post 8.6 km as printed.",
        {"scope":"combined village including Zady","district":"Sambor","parishes_as_written":"loco r. k. i g. k.",
         "post_office":"Łąka","post_distance_km":"8.6","owner_as_written":"Brückmann br. spadk.",
         "owner_identity_resolution":"unnamed heirs; not assigned to an individual"})
    pg=page("1877","165","Printed p. 165; Polona scan 168",POLONA1877+"168/",
        "8c7d32aff1071608846577bbda05d259b6f5a333913ba7bb4b2d5df09d042a77",1,"Original hamlet cross-reference.")
    row("1877:zady",pg,"Zady — postal directory cross-reference","estate_directory","1877",
        "Zady","Zady (hamlet of Voloshcha)","Zady przys. do Wołoszczy",
        "The 1877 directory independently corroborates Zady as a hamlet of Wołoszcza; not a separate ownership or population event.",
        {"locality_type":"przys.","parent_locality_as_written":"Wołoszczy"})
    assert not c.execute("PRAGMA foreign_key_check").fetchall()

if __name__ == "__main__":
    with sqlite3.connect(BASE/"voloshcha.sqlite") as c:
        c.execute("PRAGMA foreign_keys=ON")
        ingest(c)
