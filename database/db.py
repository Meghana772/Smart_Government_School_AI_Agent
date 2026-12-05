import sqlite3
from config import DB_PATH
def conn():
    c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; c.execute("PRAGMA foreign_keys=ON"); return c
def q(sql,args=(),one=False):
    c=conn()
    try: r=c.execute(sql,args).fetchall()
    finally: c.close()
    return ((dict(r[0]) if r else None) if one else [dict(i) for i in r])
def x(sql,args=()):
    c=conn()
    try:
        cur=c.execute(sql,args); c.commit(); return cur.lastrowid
    finally: c.close()
