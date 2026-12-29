"""Export the reviewed SQLite graph as deterministic, size-bounded SQL parts."""
import re
import sqlite3
import tempfile
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
LIMIT = 8 * 1024 * 1024

def dump(db=DATA / "voloshcha.sqlite", target=DATA / "sql"):
    # Each statement is indivisible; parts concatenate to exactly iterdump().
    # A new table starts a new part, so additions to that table do not shift
    # later tables. Part numbering identifies stream order, not identities.
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".sql-") as stage:
        stage = Path(stage)
        with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as conn:
            group, part, size = "header", 0, 0
            sequence = 0
            out = None
            try:
                for statement in conn.iterdump():
                    m = re.match(r'CREATE TABLE ["\x60]?([\w]+)', statement)
                    if m:
                        group, part, size = m.group(1), 0, 0
                        sequence += 1
                        if out:
                            out.close()
                            out = None
                    chunk = (statement + "\n").encode("utf-8")
                    if len(chunk) > LIMIT:
                        raise ValueError("One SQL statement exceeds the part limit")
                    if out is None or size + len(chunk) > LIMIT:
                        if out:
                            out.close()
                        part += 1
                        size = 0
                        out = (stage / f"{sequence:03d}-{group}-{part:04d}.sql").open("wb")
                    out.write(chunk)
                    size += len(chunk)
            finally:
                if out:
                    out.close()
        target.mkdir(exist_ok=True)
        for old in target.glob("*.sql"):
            if not (stage / old.name).exists():
                old.unlink()
        for new in stage.glob("*.sql"):
            new.replace(target / new.name)

if __name__ == "__main__":
    dump()
