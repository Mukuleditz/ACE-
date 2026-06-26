import subprocess, requests, os, json
from datetime import datetime

def _run(cmd, timeout=10):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except Exception as e:
        return f"Error: {e}"

def _run_json(cmd, timeout=10):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return json.loads(r.stdout)
    except Exception as e:
        return {"error": str(e)}

# ── TIME ──
def get_time():
    return datetime.now().strftime("%A, %d %B %Y — %I:%M %p")

# ── WEATHER ──
def get_weather(city="India"):
    try:
        r = requests.get(f"https://wttr.in/{city}?format=3", timeout=10)
        return r.text.strip()
    except Exception as e:
        return f"Weather error: {e}"

# ── BATTERY ──
def get_battery():
    return _run_json(["termux-battery-status"])

# ── LOCATION ──
def get_location():
    return _run_json(["termux-location", "-p", "network", "-r", "once"])

# ── WIFI INFO ──
def get_wifi():
    return _run_json(["termux-wifi-connectioninfo"])

# ── CONTACTS ──
def get_contacts():
    return _run_json(["termux-contact-list"])

# ── SMS READ ──
def read_sms(limit=5):
    return _run_json(["termux-sms-list", "-l", str(limit)])

# ── SMS SEND ──
def send_sms(number, message):
    try:
        subprocess.run(["termux-sms-send", "-n", number, message], timeout=15)
        return f"SMS sent to {number}"
    except Exception as e:
        return f"SMS error: {e}"

# ── CALL ──
def make_call(number):
    try:
        subprocess.run(["termux-telephony-call", number], timeout=10)
        return f"Calling {number}..."
    except Exception as e:
        return f"Call error: {e}"

# ── NOTIFICATIONS ──
def get_notifications():
    return _run_json(["termux-notification-list"])

# ── SEND NOTIFICATION ──
def send_notification(title, content):
    _run(["termux-notification", "--title", title, "--content", content])
    return f"Notification sent: {title}"

# ── APP LAUNCH ──
def launch_app(package):
    _run(["termux-open-url", f"package:{package}"])
    return f"Launching {package}"

# ── TORCH ──
def torch(state="on"):
    _run(["termux-torch", state])
    return f"Torch {state}"

# ── VOLUME ──
def set_volume(stream, vol):
    _run(["termux-volume", stream, str(vol)])
    return f"Volume {stream} set to {vol}"

# ── VIBRATE ──
def vibrate(ms=500):
    _run(["termux-vibrate", "-d", str(ms)])
    return f"Vibrated {ms}ms"

# ── CLIPBOARD ──
def get_clipboard():
    return _run(["termux-clipboard-get"])

def set_clipboard(text):
    subprocess.run(["termux-clipboard-set"], input=text, text=True)
    return "Clipboard set"

# ── CAMERA PHOTO ──
def take_photo(path="~/ace/photo.jpg"):
    path = os.path.expanduser(path)
    _run(["termux-camera-photo", "-c", "0", path])
    return f"Photo saved: {path}"

# ── SCREENSHOT ──
def take_screenshot(path="~/ace/screen.png"):
    path = os.path.expanduser(path)
    _run(["termux-screenshot", "-p", path])
    return f"Screenshot: {path}"

# ── CALENDAR ──
def get_calendar():
    return _run_json(["termux-calendar-list"])

# ── ALARM ──
def set_alarm(hour, minute, message="ACE Alarm"):
    _run(["termux-alarm", "-H", str(hour), "-M", str(minute), "-m", message])
    return f"Alarm set for {hour}:{minute:02d}"

# ── BRIGHTNESS ──
def set_brightness(val):
    _run(["termux-brightness", str(val)])
    return f"Brightness set to {val}"

# ── FILE READ/WRITE ──
def read_file(path):
    try:
        with open(os.path.expanduser(path)) as f:
            return f.read(3000)
    except Exception as e:
        return f"Error: {e}"

def write_file(path, content):
    try:
        with open(os.path.expanduser(path), "w") as f:
            f.write(content)
        return f"Written: {path}"
    except Exception as e:
        return f"Error: {e}"

# ── WEB SEARCH ──
def web_search(query, max_results=3):
    try:
        url = f"https://api.duckduckgo.com/?q={requests.utils.quote(query)}&format=json&no_html=1"
        r = requests.get(url, timeout=10)
        data = r.json()
        results = []
        if data.get("AbstractText"):
            results.append(data["AbstractText"])
        for t in data.get("RelatedTopics", [])[:max_results]:
            if "Text" in t:
                results.append(t["Text"])
        return results if results else ["No results found."]
    except Exception as e:
        return [f"Search error: {e}"]

# ── SYSINFO ──
def get_sysinfo():
    try:
        cpu = _run(["uptime"]).split("load average:")[-1].strip()
        mem = {}
        for line in open("/proc/meminfo").readlines()[:3]:
            k, v = line.split(":")
            mem[k.strip()] = v.strip()
        return {"cpu_load": cpu, "memory": mem}
    except Exception as e:
        return {"error": str(e)}

# ── RSS NEWS ──
def get_news(topic='india'):
    import feedparser
    feeds = {
        'india': 'https://feeds.feedburner.com/ndtvnews-india-news',
        'tech': 'https://feeds.bbci.co.uk/news/technology/rss.xml',
        'world': 'https://feeds.bbci.co.uk/news/world/rss.xml',
        'sports': 'https://feeds.bbci.co.uk/sport/rss.xml',
    }
    url = feeds.get(topic.lower(), feeds['india'])
    feed = feedparser.parse(url)
    results = []
    for entry in feed.entries[:5]:
        results.append(entry.title + ': ' + entry.get('summary','')[:100])
    return results if results else ['No news found.']

# ── TOOL MAP (ACE ke liye) ──
TOOLS = {
    "time": get_time,
    "weather": get_weather,
    "battery": get_battery,
    "location": get_location,
    "wifi": get_wifi,
    "contacts": get_contacts,
    "sms_read": read_sms,
    "notifications": get_notifications,
    "sysinfo": get_sysinfo,
    "clipboard": get_clipboard,
}

if __name__ == "__main__":
    print("Time:", get_time())
    print("Battery:", get_battery())
    print("Weather:", get_weather())
    print("Sysinfo:", get_sysinfo())
