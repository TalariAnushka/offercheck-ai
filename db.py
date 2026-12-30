import sqlite3, os, json, datetime
DB=os.environ.get("OFFERCHECK_DB", os.path.join(os.path.dirname(__file__),"offercheck.db"))
def _c():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS checks(id INTEGER PRIMARY KEY,created_at TEXT,score INT,colour TEXT,verdict TEXT,snippet TEXT,result TEXT)")
    return c
def save(text,result):
    c=_c(); cur=c.execute("INSERT INTO checks(created_at,score,colour,verdict,snippet,result) VALUES(?,?,?,?,?,?)",
        (datetime.datetime.now().isoformat(timespec="seconds"),result["score"],result["colour"],result["verdict"],text[:200],json.dumps(result)))
    c.commit(); i=cur.lastrowid; c.close(); return i
def history(limit=20):
    c=_c(); rows=[dict(r) for r in c.execute("SELECT id,created_at,score,colour,verdict,snippet FROM checks ORDER BY id DESC LIMIT ?",(limit,))]
    c.close(); return rows
