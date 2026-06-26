import sys, os, subprocess
sys.path.insert(0, os.path.expanduser("~/ace"))
from ace_tools import get_battery, get_weather, get_time, set_volume, vibrate, send_notification
from ace_reminders import add_reminder
from ace_tts import speak
from datetime import datetime, timedelta

def morning_routine():
    speak("Good morning Boss. Running morning routine.")
    b = get_battery()
    w = get_weather()
    t = get_time()
    send_notification("ACE Morning", f"Battery: {b.get('percentage')}% | Weather: {w}")
    speak(f"Battery at {b.get('percentage')} percent. Weather: {w}. Have a productive day, Boss.")
    return f"Morning routine done. Battery: {b.get('percentage')}% | {w}"

def night_routine():
    speak("Activating night mode, Boss.")
    set_volume("music", 30)
    set_volume("ring", 50)
    t = (datetime.now() + timedelta(hours=8)).strftime("%Y-%m-%d %H:%M")
    add_reminder("Good Morning Boss", "ACE online. Ready for the day.", t)
    send_notification("ACE Night Mode", "Volume reduced. Morning alarm set.")
    speak("Night mode active. Sleep well, Boss.")
    return "Night mode activated."

def focus_mode():
    speak("Focus mode engaged, Boss.")
    set_volume("music", 0)
    set_volume("ring", 0)
    vibrate(200)
    send_notification("ACE Focus Mode", "All volumes muted. Stay locked in.")
    return "Focus mode active. All distractions minimized."

def system_check():
    b = get_battery()
    w = get_weather()
    t = get_time()
    report = f"Time: {t} | Battery: {b.get('percentage')}% {b.get('status')} | Temp: {b.get('temperature')}C | Weather: {w}"
    speak(f"System check complete Boss. Battery {b.get('percentage')} percent. {w}")
    return report

def run_automation(command):
    cmd = command.lower()
    if any(w in cmd for w in ["morning", "morning routine", "good morning"]):
        return morning_routine()
    elif any(w in cmd for w in ["night", "night mode", "sleep", "goodnight"]):
        return night_routine()
    elif any(w in cmd for w in ["focus", "focus mode", "concentrate"]):
        return focus_mode()
    elif any(w in cmd for w in ["system check", "status check", "all systems"]):
        return system_check()
    return None

if __name__ == "__main__":
    print(system_check())
