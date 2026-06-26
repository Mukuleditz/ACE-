import sqlite3, json, os
from datetime import datetime

DB_PATH = os.path.expanduser("~/ace/ace_memory.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def _conn(): return sqlite3.connect(DB_PATH)

def init_db():
    with _conn() as c:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS facts(key TEXT PRIMARY KEY,value TEXT,updated_at TEXT);
            CREATE TABLE IF NOT EXISTS conversations(id INTEGER PRIMARY KEY AUTOINCREMENT,role TEXT,content TEXT,timestamp TEXT);
            CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,note TEXT,timestamp TEXT);
        """)

def remember(key,value):
    with _conn() as c:
        c.execute("INSERT INTO facts(key,value,updated_at) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value,updated_at=excluded.updated_at",(key.lower(),json.dumps(value),datetime.now().isoformat()))
    return f"Remembered: {key}"

def recall(key):
    with _conn() as c:
        r=c.execute("SELECT value FROM facts WHERE key=?",(key.lower(),)).fetchone()
    return json.loads(r[0]) if r else None

def recall_all():
    with _conn() as c:
        rows=c.execute("SELECT key,value FROM facts ORDER BY updated_at DESC").fetchall()
    return [{"key":r[0],"value":json.loads(r[1])} for r in rows]

def forget(key):
    with _conn() as c:
        c.execute("DELETE FROM facts WHERE key=?",(key.lower(),))

def save_message(role,content):
    with _conn() as c:
        c.execute("INSERT INTO conversations(role,content,timestamp) VALUES(?,?,?)",(role,content,datetime.now().isoformat()))

def get_history(limit=20):
    with _conn() as c:
        rows=c.execute("SELECT role,content FROM conversations ORDER BY id DESC LIMIT ?",(limit,)).fetchall()
    return [{"role":r[0],"content":r[1]} for r in reversed(rows)]

def clear_history():
    with _conn() as c:
        c.execute("DELETE FROM conversations")

def log_event(title,note=""):
    with _conn() as c:
        c.execute("INSERT INTO events(title,note,timestamp) VALUES(?,?,?)",(title,note,datetime.now().isoformat()))

def get_memory_context():
    facts=recall_all()
    if not facts: return ""
    return "[MEMORY]\n"+"\n".join(f"  {f['key']}: {f['value']}" for f in facts[:15])

if __name__=="__main__":
    init_db()
    remember("owner","Kamal")
    remember("ai_name","ACE")
    print(get_memory_context())
