# Voloshcha Historical Atlas / Волоща

A community historical-population index for Voloshcha (Wołoszcza), Galicia, Ukraine. The public site is [voloshcha.brandyapple.com](https://voloshcha.brandyapple.com). This is a bounded pilot, not a complete parish index.

## Scope and approach

- Evidence-first SQLite with permanent person UUIDs, separate source observations, events, typed participation, relationship assertions and identity decisions. Model is aligned conceptually with [PiCo](https://personsincontext.org/model/); formal RDF conformance is future work.
- Canonical Ukrainian Cyrillic names, Latin aliases and exact historical source names are separate fields. Proposed normalizations are labeled. Women use maiden names when documented. The identity of same-named people is not assumed, and uncertain relationships are labeled.
- All original records are referenced by holding institution/collection or book, folio or digital page, entry/row, event date (where known), and links. No scans, private family materials, or archive credentials are stored in this repo or hosted on the site.
- English default/fallback; automatic browser-language matching with manual switching: English, Ukrainian, Polish, Russian. Historical content remains in the original language/script and citation links remain unchanged.
- Static Python generator, no server database requirement. Permanent UUID pages, browser search, event and relationship navigation, GEDCOM 7 family exports, CSV and JSON datasets. GEDCOM intentionally excludes uncertain/disputed parent claims and non-family roles.
- WebMCP tools exposed in the browser only, implementing the [WebMCP Dec 24 2026 draft](https://webmachinelearning.github.io/webmcp/) and current Chromium preview API by feature detection. Read-only, using the same search and traversal implementation as the UI.

The site publishes an [agent guide](https://voloshcha.brandyapple.com/llms.txt), Markdown profiles, machine-readable coverage, and stable UUIDs for provisional house-number designations. House-number records are linked to original events, not assumed to represent the same physical building across renumbering.

## Build

```
python3 restore.py
python3 build.py
node tests/test.mjs
python3 -m http.server --directory dist 8000
```

For browser checks install Playwright; on Mac use `python3 tests/browser.py` (uses installed Chrome, enables WebMCP preview only for the isolated browser test). The museum death register is indexed from its first surviving entries in 1785 through 1799 (282 death entries across PDF pages 6–20, with page 20 partial at the 1800 boundary). Explicit neighboring village references are preserved. Counts in the generated coverage report include provisional identities, not necessarily unique reconciled people. Page coverage is incomplete; numbers are generated from the database, not hard-coded on the website.

## Contributing a source batch

The canonical data is the ordered SQL stream in `data/sql/`, divided into parts of at most 8 MiB. The generated local `data/voloshcha.sqlite` is not tracked. On a fresh checkout, run `python3 restore.py` (also automatic on the first build). After switching branches, run `python3 restore.py --force` to regenerate from that branch **only after saving any intended database changes**; it replaces the local database. Add data atomically using an auditable ingestion script, logically one archival volume or decade at a time. Run `python3 dump.py` to write deterministic SQL parts; include those changes and the ingestion fixtures in the PR. CI materializes the database from the tracked parts, re-ingests all sources, and checks that no part changes or appears untracked. Do not create names from guesses without labeling; distinguish historical readings, proposed normalization and established identities. Use page coverage to track complete vs partial transcription. Cite original record links instead of adding image files. Only carefully reviewed historical data are eligible for public export; avoid recent records or data about living persons. CI automatically validates the database and builds the static artifact on pull requests and commits to main.

Data and contributed transcriptions are licensed CC BY 4.0; original archive materials are not licensed by this project. Code MIT.

## Deployment

Production uses a standalone, read-only Nginx container on the existing Traefik network and TLS resolver, with static releases switched by an atomic symlink. `deploy/release.sh` builds, tests and uploads a release from a maintainer's authorized machine; CI builds an independently validated artifact on every PR and main push. No archive images or operational credentials are shipped. After a successful release, bounded cleanup retains the active revision and ten newest complete static builds for rollback; it ignores symlinks, incomplete builds and unrelated directories. The source database and Git history are not touched. Use `deploy/prune_releases.py --web-root PATH` on the server for a dry run, or add `--apply` for bounded cleanup. Browser-native WebMCP registration and invocation were verified against the production HTTPS URL using Chromium's enabled preview feature.

### Identity reconciliation
Source observations retain their independent UUIDs and citations. Following each batch, review possible matches across the entire database using dates, kinship, roles, name variants, localities and numbered houses. Run `python3 data/review_candidates.py` to find candidate same-name identities (shared house/locality first); visually compare records and reject or defer ambiguous cases. Record explicit accepted matches in `data/reconciliations.tsv`; `python3 data/reconcile.py` reassigns observed roles and edges, records identity decisions/evidence, and retains the absorbed UUID as a permanent redirect. Export resolves redirect chains to their final active person and preserves earlier decision provenance; cycles and missing targets fail the build. Same-name people are not auto-merged. Uncertain matches remain provisional; e.g. a child bearing the father's name must remain distinct. The site displays one result per currently reconstructed person, with source-backed roles and house numbers to distinguish unresolved namesakes.

### 1785–1790 certified births
All 175 entries in TsDIAL fond 201, opis 4a, file 953, images 4317–4323, through the December 12, 1790 entry and certification dated January 5, 1837, are indexed as distinct birth and baptism events. The scans remain at the archive; page URLs and SHA-256 receipts identify the images. Raw transcriptions include the full parent and sponsor phrases; expressly named maternal fathers and sponsor spouses/parents are represented as referenced individuals, not asserted to be physically present or resident at the recorded house. Normalized Cyrillic and Latin names are proposed and retain source spellings; a child's proposed family surname comes from a named father, while a married woman's maiden surname is never assumed from a husband. The invalid literal February 29, 1785 is represented with month precision. Identity decisions are recorded separately, including cross-register birth/death links, twins sharing parents but not identity, and evidence-supported sibling groups.

### 1791–1800 certified births
All 360 visible birth and baptism entries in the next certified series of TsDIAL 201/4a/953 (title image 4327; register images 4328–4338; certification on image 4338 dated 10 December 1837) have been transcribed. The last two December 1800 entries lack day numerals; an apparent August 32 entry likewise has month precision rather than an invented day. Entries with missing names, dates, house numbers or sponsors remain visible and source-linked. An unnamed child retains a stable record identity. The 1799–1800 entries document the Michael Necypor–Olena Lew household across numbers 72 and 80, allowing reconciliation of earlier birth and death records while preserving already-published profile UUIDs. Distinct named children and unresolved sponsors with insufficient evidence stay separate. The following image 4339 begins the marriage series.

### 1791–1800 certified marriages
Every one of the 71 visible marriages (images 4339–4342, certification image 4343) has its own event, two spouse observations, ages, recorded bachelor/widow status, explicitly named paternal relationships and all legible witnesses, with line-specific citations. A widow's recorded former spouse is distinguished from her parents and from the new spouse. Cross-register reasoning includes Daniel Szakali at house 23: marriage to Barbara in 1791, their son's birth and Barbara's death in March 1793, his May remarriage to Praxeda as a widower, and another birth in 1794. Contextual evidence about decisions is versioned in `data/reconciliation_context.tsv` to attach intermediate documents as well as the direct records. Search groups overlapping normalized full-name aliases for presentation only and distinguishes separately anchored or reconciled profiles from unresolved source mentions. Every underlying UUID and cited observation remains available; name grouping does not merge or assert identity.
