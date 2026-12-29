"""Materialize the generated SQLite graph from tracked SQL parts."""
import argparse
import os
import sqlite3
import tempfile
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

def restore(target=DATA / "voloshcha.sqlite", *, force=False):
    if target.exists() and not force:
        return
    if any(Path(str(target)+suffix).exists() for suffix in ("-wal", "-shm", "-journal")):
        raise RuntimeError("Close writers before replacing the generated database")
    parts = sorted((DATA / "sql").glob("*.sql"))
    if not parts:
        raise RuntimeError("No canonical SQL parts; checkout the complete repository")
    fd, filename = tempfile.mkstemp(dir=target.parent, prefix=".restore-", suffix=".sqlite")
    os.close(fd)
    tmp = Path(filename)
    try:
        conn = sqlite3.connect(tmp)
        try:
            pending = ""
            for path in parts:
                with path.open(encoding="utf-8", newline="") as source:
                    for line in source:
                        pending += line
                        if sqlite3.complete_statement(pending):
                            conn.execute(pending)
                            pending = ""
            if pending.strip() or conn.in_transaction:
                raise RuntimeError("Incomplete SQL stream or missing COMMIT")
            if conn.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise RuntimeError("SQLite integrity check failed")
            if conn.execute("PRAGMA foreign_key_check").fetchone() is not None:
                raise RuntimeError("SQLite foreign key check failed")
        finally:
            conn.close()
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Replace locally generated SQLite from tracked SQL (discards unsaved database changes)")
    parser.add_argument("--output", type=Path, default=DATA / "voloshcha.sqlite")
    args = parser.parse_args()
    restore(args.output, force=args.force)
