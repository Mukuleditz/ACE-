import sys, os, json, math, re
sys.path.insert(0, os.path.expanduser("~/ace"))
from ace_memory import _conn
from datetime import datetime

# ══════════════════════════════
# 🧮 CALCULATOR
# ══════════════════════════════
def calculate(expr):
    try:
        expr = expr.lower()
        expr = expr.replace("^", "**")
        expr = expr.replace("sqrt", "math.sqrt")
        expr = expr.replace("sin", "math.sin")
        expr = expr.replace("cos", "math.cos")
        expr = expr.replace("tan", "math.tan")
        expr = expr.replace("pi", str(math.pi))
        result = eval(expr, {"math": math, "__builtins__": {}})
        return f"Result: {result}"
    except Exception as e:
        return f"Calculation error: {e}"

def convert_currency(amount, from_cur, to_cur):
    try:
        import requests
        r = requests.get(f"https://api.exchangerate-api.com/v4/latest/{from_cur.upper()}", timeout=10)
        rates = r.json()["rates"]
        result = amount * rates.get(to_cur.upper(), 0)
        return f"{amount} {from_cur.upper()} = {result:.2f} {to_cur.upper()}"
    except Exception as e:
        return f"Currency error: {e}"

def convert_unit(value, from_unit, to_unit):
    conversions = {
        ("km", "miles"): 0.621371,
        ("miles", "km"): 1.60934,
        ("kg", "lbs"): 2.20462,
        ("lbs", "kg"): 0.453592,
        ("celsius", "fahrenheit"): lambda x: x * 9/5 + 32,
        ("fahrenheit", "celsius"): lambda x: (x - 32) * 5/9,
        ("meter", "feet"): 3.28084,
        ("feet", "meter"): 0.3048,
    }
    key = (from_unit.lower(), to_unit.lower())
    conv = conversions.get(key)
    if conv is None:
        return f"Conversion not supported"
    result = conv(value) if callable(conv) else value * conv
    return f"{value} {from_unit} = {result:.4f} {to_unit}"

def emi_calculator(principal, rate, months):
    try:
        r = rate / (12 * 100)
        emi = principal * r * (1 + r)**months / ((1 + r)**months - 1)
        total = emi * months
        interest = total - principal
        return f"EMI: ₹{emi:.2f}/month | Total: ₹{total:.2f} | Interest: ₹{interest:.2f}"
    except Exception as e:
        return f"EMI error: {e}"

# ══════════════════════════════
# 📝 NOTES & TODO
# ══════════════════════════════
def init_notes():
    with _conn() as c:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, content TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS todos(id INTEGER PRIMARY KEY AUTOINCREMENT, task TEXT, done INTEGER DEFAULT 0, created_at TEXT);
        """)

def add_note(title, content):
    init_notes()
    with _conn() as c:
        c.execute("INSERT INTO notes(title,content,created_at) VALUES(?,?,?)", (title, content, datetime.now().isoformat()))
    return f"Note saved: {title}"

def get_notes():
    init_notes()
    with _conn() as c:
        rows = c.execute("SELECT id,title,content,created_at FROM notes ORDER BY id DESC LIMIT 10").fetchall()
    return [{"id": r[0], "title": r[1], "content": r[2], "time": r[3]} for r in rows]

def add_todo(task):
    init_notes()
    with _conn() as c:
        c.execute("INSERT INTO todos(task,created_at) VALUES(?,?)", (task, datetime.now().isoformat()))
    return f"Todo added: {task}"

def get_todos():
    init_notes()
    with _conn() as c:
        rows = c.execute("SELECT id,task,done FROM todos WHERE done=0 ORDER BY id DESC").fetchall()
    return [{"id": r[0], "task": r[1], "done": r[2]} for r in rows]

def complete_todo(tid):
    with _conn() as c:
        c.execute("UPDATE todos SET done=1 WHERE id=?", (tid,))
    return f"Todo #{tid} completed!"

# ══════════════════════════════
# 📊 DATA ANALYSIS
# ══════════════════════════════
def analyze_csv(path):
    try:
        import csv
        path = os.path.expanduser(path)
        with open(path) as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        if not rows:
            return "Empty CSV"
        cols = list(rows[0].keys())
        total = len(rows)
        numeric = {}
        for col in cols:
            try:
                vals = [float(r[col]) for r in rows if r[col]]
                numeric[col] = {
                    "min": min(vals),
                    "max": max(vals),
                    "avg": sum(vals)/len(vals),
                    "sum": sum(vals)
                }
            except:
                pass
        result = f"Rows: {total} | Columns: {len(cols)}\n"
        for col, stats in numeric.items():
            result += f"{col}: min={stats['min']:.2f} max={stats['max']:.2f} avg={stats['avg']:.2f}\n"
        return result
    except Exception as e:
        return f"CSV error: {e}"

def quick_stats(numbers):
    try:
        nums = [float(x.strip()) for x in numbers.split(",")]
        avg = sum(nums)/len(nums)
        return f"Count:{len(nums)} Sum:{sum(nums):.2f} Avg:{avg:.2f} Min:{min(nums):.2f} Max:{max(nums):.2f}"
    except Exception as e:
        return f"Stats error: {e}"

# ══════════════════════════════
# 🔐 PASSWORD MANAGER
# ══════════════════════════════
def init_passwords():
    with _conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS passwords(id INTEGER PRIMARY KEY AUTOINCREMENT, site TEXT, username TEXT, password TEXT, created_at TEXT)")

def save_password(site, username, password):
    init_passwords()
    with _conn() as c:
        c.execute("INSERT INTO passwords(site,username,password,created_at) VALUES(?,?,?,?)",
                  (site, username, password, datetime.now().isoformat()))
    return f"Password saved for {site}"

def get_password(site):
    init_passwords()
    with _conn() as c:
        row = c.execute("SELECT username,password FROM passwords WHERE site LIKE ?", (f"%{site}%",)).fetchone()
    if row:
        return f"Site: {site} | User: {row[0]} | Pass: {row[1]}"
    return f"No password found for {site}"

def generate_password(length=16):
    import random, string
    chars = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(random.choices(chars, k=length))

# ══════════════════════════════
# 🌍 LANGUAGE TOOLS
# ══════════════════════════════
def translate(text, to_lang="en"):
    try:
        import requests
        url = f"https://api.mymemory.translated.net/get?q={requests.utils.quote(text)}&langpair=auto|{to_lang}"
        r = requests.get(url, timeout=10)
        return r.json()["responseData"]["translatedText"]
    except Exception as e:
        return f"Translation error: {e}"

def dictionary(word):
    try:
        import requests
        r = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}", timeout=10)
        data = r.json()[0]
        meaning = data["meanings"][0]["definitions"][0]["definition"]
        return f"{word}: {meaning}"
    except Exception as e:
        return f"Dictionary error: {e}"

# ══════════════════════════════
# INTENT HANDLER
# ══════════════════════════════
def handle_extras(msg):
    msg_lower = msg.lower()
    result = None

    # Calculator
    if any(w in msg_lower for w in ["calculate", "calc", "=", "solve", "math"]):
        expr = msg_lower.replace("calculate","").replace("calc","").replace("solve","").replace("math","").strip()
        result = calculate(expr)

    # EMI
    elif "emi" in msg_lower:
        result = "Boss, format: 'emi 500000 8.5 24' (principal rate months)"

    # Unit convert
    elif "convert" in msg_lower:
        result = "Boss, format: 'convert 100 km miles'"

    # Stats
    elif any(w in msg_lower for w in ["stats", "average", "statistics"]):
        nums = re.findall(r"[\d.]+", msg)
        if nums:
            result = quick_stats(",".join(nums))

    # Notes
    elif any(w in msg_lower for w in ["save note", "add note", "note karo"]):
        content = msg_lower.replace("save note","").replace("add note","").replace("note karo","").strip()
        result = add_note("Quick Note", content)

    elif any(w in msg_lower for w in ["show notes", "my notes", "notes dikhao"]):
        notes = get_notes()
        if notes:
            result = "\n".join([f"• {n['title']}: {n['content'][:50]}" for n in notes])
        else:
            result = "No notes saved."

    # Todo
    elif any(w in msg_lower for w in ["add todo", "todo add", "task add"]):
        task = msg_lower.replace("add todo","").replace("todo add","").replace("task add","").strip()
        result = add_todo(task)

    elif any(w in msg_lower for w in ["show todo", "my tasks", "todo list"]):
        todos = get_todos()
        if todos:
            result = "\n".join([f"#{t['id']} {t['task']}" for t in todos])
        else:
            result = "No pending tasks."

    # Password
    elif any(w in msg_lower for w in ["save password", "store password"]):
        result = "Boss, format: 'save password gmail user@gmail.com mypass123'"

    elif any(w in msg_lower for w in ["get password", "password for"]):
        site = msg_lower.replace("get password","").replace("password for","").strip()
        result = get_password(site)

    elif "generate password" in msg_lower:
        result = f"Generated: {generate_password()}"

    # Translate
    elif any(w in msg_lower for w in ["translate", "hindi mein", "english mein"]):
        to = "hi" if "hindi" in msg_lower else "en"
        text = msg_lower.replace("translate","").replace("hindi mein","").replace("english mein","").strip()
        result = translate(text, to)

    # Dictionary
    elif any(w in msg_lower for w in ["meaning of", "define", "dictionary"]):
        word = msg_lower.replace("meaning of","").replace("define","").replace("dictionary","").strip().split()[0]
        result = dictionary(word)

    return result

if __name__ == "__main__":
    print(calculate("2 + 2 * 10"))
    print(convert_unit(100, "km", "miles"))
    print(quick_stats("10, 20, 30, 40, 50"))
    print(generate_password())
    print(dictionary("intelligence"))
