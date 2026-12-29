PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS schema_version(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS source (
  id TEXT PRIMARY KEY CHECK(length(id)=36), archive_ref TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL, canonical_url TEXT NOT NULL, artifact_sha256 TEXT,
  edition_kind TEXT NOT NULL CHECK(edition_kind IN('original','certified_copy','index','other')),
  source_script TEXT, rights_note TEXT NOT NULL DEFAULT 'Review before publication'
);
CREATE TABLE IF NOT EXISTS page (
  id TEXT PRIMARY KEY CHECK(length(id)=36), source_id TEXT NOT NULL REFERENCES source(id),
  locator TEXT NOT NULL, canonical_url TEXT NOT NULL, artifact_sha256 TEXT,
  status TEXT NOT NULL CHECK(status IN('pending','partial','transcribed','verified','unreadable','non_record')),
  expected_rows INTEGER CHECK(expected_rows>=0), notes TEXT,
  UNIQUE(source_id,locator)
);
CREATE TABLE IF NOT EXISTS record (
  id TEXT PRIMARY KEY CHECK(length(id)=36), page_id TEXT NOT NULL REFERENCES page(id),
  row_locator TEXT NOT NULL, record_type TEXT NOT NULL, exact_transcription TEXT NOT NULL,
  source_script TEXT NOT NULL, confidence TEXT NOT NULL CHECK(confidence IN('clear','qualified','uncertain')),
  notes TEXT, UNIQUE(page_id,row_locator)
);
CREATE TABLE IF NOT EXISTS person (
  id TEXT PRIMARY KEY CHECK(length(id)=36), created_at TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN('provisional','reconciled','redirected')),
  redirected_to TEXT REFERENCES person(id), CHECK(redirected_to IS NULL OR redirected_to<>id)
);
CREATE TABLE IF NOT EXISTS event (
  id TEXT PRIMARY KEY CHECK(length(id)=36), event_type TEXT NOT NULL,
  date_original TEXT, date_normalized TEXT, date_precision TEXT NOT NULL,
  calendar TEXT, locality_original TEXT, locality_normalized TEXT,
  house_number_original TEXT, source_record_id TEXT NOT NULL REFERENCES record(id)
);
CREATE TABLE IF NOT EXISTS observation (
  id TEXT PRIMARY KEY CHECK(length(id)=36), source_record_id TEXT NOT NULL REFERENCES record(id),
  person_id TEXT NOT NULL REFERENCES person(id), role TEXT NOT NULL, name_as_written TEXT NOT NULL,
  source_script TEXT NOT NULL, age_literal TEXT, notes TEXT,
  UNIQUE(source_record_id,role,id)
);
CREATE TABLE IF NOT EXISTS event_participation (
  event_id TEXT NOT NULL REFERENCES event(id), observation_id TEXT NOT NULL REFERENCES observation(id),
  role TEXT NOT NULL, PRIMARY KEY(event_id,observation_id,role)
);
CREATE TABLE IF NOT EXISTS name_form (
  id TEXT PRIMARY KEY CHECK(length(id)=36), person_id TEXT NOT NULL REFERENCES person(id),
  observation_id TEXT REFERENCES observation(id), name TEXT NOT NULL,
  script TEXT NOT NULL, language TEXT, kind TEXT NOT NULL CHECK(kind IN('as_written','canonical_ukrainian','latin_alias','other_alias')),
  verification TEXT NOT NULL CHECK(verification IN('observed','proposed','verified')), notes TEXT
);
CREATE TABLE IF NOT EXISTS relationship_assertion (
  id TEXT PRIMARY KEY CHECK(length(id)=36),
  subject_person_id TEXT NOT NULL REFERENCES person(id), predicate TEXT NOT NULL,
  object_person_id TEXT NOT NULL REFERENCES person(id),
  event_id TEXT REFERENCES event(id), record_id TEXT NOT NULL REFERENCES record(id),
  status TEXT NOT NULL CHECK(status IN('observed','hypothesis','confirmed','rejected')),
  notes TEXT
);
CREATE TABLE IF NOT EXISTS identity_decision (
  id TEXT PRIMARY KEY CHECK(length(id)=36), source_observation_id TEXT NOT NULL REFERENCES observation(id),
  candidate_person_id TEXT NOT NULL REFERENCES person(id),
  disposition TEXT NOT NULL CHECK(disposition IN('candidate','accepted','rejected','superseded')),
  reason TEXT NOT NULL, decided_at TEXT NOT NULL, supersedes_id TEXT REFERENCES identity_decision(id)
);
CREATE TABLE IF NOT EXISTS decision_evidence (
  decision_id TEXT NOT NULL REFERENCES identity_decision(id), record_id TEXT NOT NULL REFERENCES record(id),
  stance TEXT NOT NULL CHECK(stance IN('supports','contradicts','context')), PRIMARY KEY(decision_id,record_id)
);
CREATE INDEX IF NOT EXISTS obs_person_idx ON observation(person_id);
CREATE INDEX IF NOT EXISTS name_lookup_idx ON name_form(name);
CREATE INDEX IF NOT EXISTS event_date_idx ON event(date_normalized);
CREATE VIEW IF NOT EXISTS graph_edges AS
SELECT p.person_id AS source, 'participates:'||ep.role AS predicate, ep.event_id AS target, p.source_record_id AS evidence, 'observed' AS status
FROM event_participation ep JOIN observation p ON p.id=ep.observation_id
UNION ALL SELECT subject_person_id, predicate, object_person_id, record_id, status FROM relationship_assertion;
CREATE TABLE IF NOT EXISTS record_field (
  record_id TEXT NOT NULL REFERENCES record(id), field_key TEXT NOT NULL,
  value_as_written TEXT, value_normalized TEXT, verification TEXT NOT NULL CHECK(verification IN('clear','qualified','uncertain','blank','not_applicable')),
  notes TEXT, PRIMARY KEY(record_id,field_key)
);
-- A recorded number is not a physical building identity. A designation is
-- scoped to the source-reported locality and known numbering era; unknown
-- locality/era groups are explicitly provisional search buckets.
CREATE TABLE IF NOT EXISTS house_designation (
  id TEXT PRIMARY KEY CHECK(length(id)=36),
  number_literal TEXT NOT NULL,
  locality_scope TEXT NOT NULL,
  numbering_era TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN('provisional','verified')),
  UNIQUE(number_literal,locality_scope,numbering_era)
);
CREATE TABLE IF NOT EXISTS house_number_observation (
  id TEXT PRIMARY KEY CHECK(length(id)=36),
  designation_id TEXT NOT NULL REFERENCES house_designation(id),
  event_id TEXT NOT NULL REFERENCES event(id),
  record_id TEXT NOT NULL REFERENCES record(id),
  number_literal TEXT NOT NULL,
  locality_original TEXT,
  role TEXT NOT NULL DEFAULT 'unspecified',
  UNIQUE(event_id,number_literal)
);
-- Reserved for evidence-supported reconstruction of actual physical houses.
CREATE TABLE IF NOT EXISTS historical_house (
  id TEXT PRIMARY KEY CHECK(length(id)=36),
  status TEXT NOT NULL CHECK(status IN('provisional','reconciled')),
  notes TEXT
);
CREATE TABLE IF NOT EXISTS house_identity_assertion (
  id TEXT PRIMARY KEY CHECK(length(id)=36),
  designation_id TEXT NOT NULL REFERENCES house_designation(id),
  house_id TEXT NOT NULL REFERENCES historical_house(id),
  record_id TEXT NOT NULL REFERENCES record(id),
  status TEXT NOT NULL CHECK(status IN('hypothesis','confirmed','rejected')),
  notes TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS house_observation_designation_idx ON house_number_observation(designation_id);
-- A historical certified duplicate is a second source row, not a second life event.
CREATE TABLE IF NOT EXISTS record_equivalence (
  comparison_record_id TEXT PRIMARY KEY REFERENCES record(id),
  original_record_id TEXT NOT NULL REFERENCES record(id),
  relationship TEXT NOT NULL CHECK(relationship IN('certified_copy_of','parallel_register_entry','earlier_transcription_of')),
  review_note TEXT,
  CHECK(comparison_record_id<>original_record_id)
);
