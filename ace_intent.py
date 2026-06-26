import sys, os
sys.path.insert(0, os.path.expanduser("~/ace"))
from ace_tools import *

def handle_intent(msg):
    msg_lower = msg.lower()
    result = None

    if any(w in msg_lower for w in ["time", "baje", "waqt"]):
        result = get_time()

    elif any(w in msg_lower for w in ["weather", "mausam", "temperature"]):
        result = get_weather()

    elif any(w in msg_lower for w in ["battery", "charge", "percent"]):
        b = get_battery()
        result = f"Battery {b.get('percentage')}% - {b.get('status')} - Temp {b.get('temperature')}C"

    elif any(w in msg_lower for w in ["wifi", "network", "internet"]):
        w = get_wifi()
        result = f"WiFi: {w.get('ssid','?')} - IP: {w.get('ip','?')}"

    elif any(w in msg_lower for w in ["news", "khabar", "headlines", "latest news"]):
        news = get_news("india")
        result = "\n".join(news[:3])

    elif any(w in msg_lower for w in ["tech news"]):
        news = get_news("tech")
        result = "\n".join(news[:3])

    elif any(w in msg_lower for w in ["sms", "messages"]):
        msgs = read_sms(3)
        if isinstance(msgs, list):
            result = "\n".join([f"{m.get('sender','?')}: {m.get('body','')[:60]}" for m in msgs])

    elif any(w in msg_lower for w in ["notification", "notif"]):
        notifs = get_notifications()
        if isinstance(notifs, list) and notifs:
            result = "\n".join([f"{n.get('app','?')}: {n.get('title','')}" for n in notifs[:5]])

    elif any(w in msg_lower for w in ["torch on", "flashlight on"]):
        result = torch("on")

    elif any(w in msg_lower for w in ["torch off", "flashlight off"]):
        result = torch("off")

    elif any(w in msg_lower for w in ["vibrate"]):
        result = vibrate(500)

    elif any(w in msg_lower for w in ["clipboard"]):
        result = get_clipboard()

    elif any(w in msg_lower for w in ["location", "kahan hoon"]):
        loc = get_location()
        if isinstance(loc, dict):
            result = f"Lat: {loc.get('latitude','?')} Long: {loc.get('longitude','?')}"

    elif any(w in msg_lower for w in ["photo", "camera", "selfie"]):
        result = take_photo()

    elif any(w in msg_lower for w in ["search", "find", "google"]):
        query = msg_lower
        for w in ["search", "find", "google"]:
            query = query.replace(w, "").strip()
        results = web_search(query)
        result = "\n".join(results[:2])

    return result

if __name__ == "__main__":
    print(handle_intent("battery kitni hai"))
    print(handle_intent("latest news"))
