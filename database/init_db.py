import os
from config import DB_PATH, BASE
from database.db import conn
def init(reset=False):
    if reset and os.path.exists(DB_PATH): os.remove(DB_PATH)
    c=conn()
    c.executescript(open(os.path.join(BASE,"database","schema.sql")).read()); c.commit()
    n=c.execute("SELECT COUNT(*) FROM schools").fetchone()[0]; c.close()
    if n==0:
        from database.seed_data import seed; seed()
