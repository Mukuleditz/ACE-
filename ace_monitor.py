import time, os, sys, subprocess
sys.path.insert(0, os.path.expanduser("~/ace"))
from ace_tools import get_battery, get_weather
from ace_memory import log_event, remember
from ace_tts import speak

BATTERY_LOW = 20
BATTERY_CRITICAL = 10
CHECK_INTERVAL = 300  # 5 minutes

alerted = {}

def check_battery():
    b = get_battery()
    pct = b.get("percentage", 100)
    status = b.get("status", "")

    if pct <= BATTERY_CRITICAL and not alerted.get("critical"):
        speak(f"Boss, critical alert. Battery at {pct} percent. Plug in immediately.")
        send_notif("ACE ALERT", f"Battery critical: {pct}%")
        alerted["critical"] = True
        alerted["low"] = True

    elif pct <= BATTERY_LOW and not alerted.get("low"):
        speak(f"Boss, battery dropping to {pct} percent. Recommend charging soon.")
        send_notif("ACE Alert", f"Battery low: {pct}%")
        alerted["low"] = True

    if pct > 30:
        alerted.clear()

def check_weather():
    try:
        w = get_weather()
        remember("last_weather", w)
    except:
        pass

def send_notif(title, content):
    try:
        subprocess.run(["termux-notification", "--title", title, "--content", content])
    except:
        pass

def morning_brief():
    hour = time.localtime().tm_hour
    if hour == 8 and not alerted.get("morning"):
        w = get_weather()
        speak(f"Good morning Boss. Weather today: {w}. ACE systems all online.")
        send_notif("ACE Morning Brief", f"Weather: {w}")
        alerted["morning"] = True
    if hour == 9:
        alerted.pop("morning", None)

def run():
    speak("ACE monitor online, Boss. All systems being watched.")
    while True:
        try:
            check_battery()
            check_weather()
            morning_brief()
        except Exception as e:
            log_event("monitor_error", str(e))
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    run()
