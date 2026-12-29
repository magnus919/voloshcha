CREATE TABLE house_identity_assertion (
  id TEXT PRIMARY KEY CHECK(length(id)=36),
  designation_id TEXT NOT NULL REFERENCES house_designation(id),
  house_id TEXT NOT NULL REFERENCES historical_house(id),
  record_id TEXT NOT NULL REFERENCES record(id),
  status TEXT NOT NULL CHECK(status IN('hypothesis','confirmed','rejected')),
  notes TEXT NOT NULL
);
