CREATE TABLE historical_house (
  id TEXT PRIMARY KEY CHECK(length(id)=36),
  status TEXT NOT NULL CHECK(status IN('provisional','reconciled')),
  notes TEXT
);
