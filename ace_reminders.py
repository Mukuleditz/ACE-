import sqlite3, os, sys, time, subprocess, threading
sys.path.insert(0, os.path.expanduser("~/ace"))
from ace_memory import _conn
from ace_tts import speak
from datetime import datetime

def init_reminders():
    with _conn() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                note TEXT,
                remind_at TEXT,
                done INTEGER DEFAULT 0
            )
        """)

def add_reminder(title, note="", remind_at=None):
    with _conn() as c:
        c.execute("INSERT INTO reminders (title, note, remind_at) VALUES (?,?,?)",
                  (title, note, remind_at))
    return f"Reminder set: {title} at {remind_at}"

def get_reminders():
    with _conn() as c:
        rows = c.execute(
            "SELECT id, title, note, remind_at FROM reminders WHERE done=0 ORDER BY remind_at"
        ).fetchall()
    return [{"id": r[0], "title": r[1], "note": r[2], "time": r[3]} for r in rows]

def mark_done(rid):
    with _conn() as c:
        c.execute("UPDATE reminders SET done=1 WHERE id=?", (rid,))

def send_notif(title, content):
    try:
        subprocess.run(["termux-notification", "--title", title, "--content", content])
    except:
        pass

def reminder_loop():
    init_reminders()
    while True:
        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            with _conn() as c:
                rows = c.execute(
                    "SELECT id, title, note FROM reminders WHERE done=0 AND remind_at=?",
                    (now,)
                ).fetchall()
            for r in rows:
                speak(f"Boss, reminder: {r[1]}. {r[2]}")
                send_notif(f"ACE: {r[1]}", r[2])
                mark_done(r[0])
        except Exception as e:
            pass
        time.sleep(30)

if __name__ == "__main__":
    init_reminders()
    print("Reminder system online.")
    t = threading.Thread(target=reminder_loop, daemon=True)
    t.start()
    
    # Test
    from datetime import datetime, timedelta
    future = (datetime.now() + timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M")
    add_reminder("Test Reminder", "ACE reminder system working!", future)
    print(get_reminders())
    time.sleep(90)
