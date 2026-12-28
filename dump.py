import sqlite3
from pathlib import Path
p=Path(__file__).parent/'data'
with sqlite3.connect(f"file:{p/'voloshcha.sqlite'}?mode=ro",uri=True) as c:
 (p/'voloshcha.sql').write_text('\n'.join(c.iterdump())+'\n')
