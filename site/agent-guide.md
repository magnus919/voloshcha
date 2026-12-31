# Agent guide to the Voloshcha Historical Atlas

## Retrieval

Start with coverage.json for current dataset counts and completeness. Search people.csv or the people array in data.json by name (include historical spelling variants, Latin and Cyrillic). Use the stable UUID to open /people/<uuid>/ or /people/<uuid>/index.md. In a WebMCP-capable browser, search_people and get_person provide these same records. get_relationships traverses a person's evidence-backed social and family network; get_citation takes the source-record UUID. get_coverage returns the current coverage. Search options include house (literal number on an associated event, not necessarily residence) and year (dated life events bracketing the year; open-ended unknown lifespans are excluded).

For a recorded house number, search houses.csv or search_house_numbers; get_house_timeline takes the designation UUID. /houses/<uuid>/index.md shows the recorded timeline and source references. These are provisional search groups, not proof that all participants lived in one physical house.

## Data semantics

- people: stable person ID, identity status and proposed/observed name forms. Provisional identities may represent the same historical person; do not assume they are distinct or merge them merely by name.
- observations: source-record ID, person ID, name as written, role and literal age. Names as written take precedence over proposed modern forms.
- events: event type, normalized date (where possible), original date, precision, original and normalized locality, literal house number, source record ID. Same-date events are not necessarily the same event. An event may contain multiple house numbers without role attribution.
- relationships: subject, predicate, object, status and source ID; observed means supported by the record's wording, hypothesis means unresolved, confirmed means reconciled evidence. A sponsor or witness is not necessarily a biological relative.
- records and fields: source reference, written citation, page and row locator, exact/qualified transcription, original URI and additional source comparisons. A certified copy of an original is not independent evidence.
- houses and house_observations: stable UUID of a number designation, locality scope and explicitly unresolved numbering era; each event/number occurrence has its own UUID and citation via record_id. A designation is not a verified structure. Unstated locality and renumbering can make matching numbers unrelated. Physical-house reconciliation requires documentary evidence; later allocations may have different designation UUIDs.
- Coverage is incomplete. Absence from the atlas is not evidence of absence from the village.

## Citation and interpretation

Cite holding institution or book, page/row, event date, original source URL, and qualified words exactly as recorded. Review the original archival page when a conclusion depends on uncertain handwriting. Preserve contradictory claims; do not fill missing names, dates, places or relationships from inference without labeling the claim. No archival scans are hosted here. The contributed data are CC BY 4.0; original documents remain at their respective institutions.

Use get_village_history with optional year_from, year_to, type, offset and limit to retrieve source-linked community events and aggregate population, livestock and cadastral statistics without fabricating people or house identities. Parish counts, village components, gmina census totals and separate estates have distinct scopes. The economic census distinguishes livestock by municipality or estate and combined cadastral area. Do not sum components again or assign individual identities. The same chronological community history is available at /#history.
