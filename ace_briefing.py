import sys, os, requests, time
sys.path.insert(0, os.path.expanduser("~/ace"))
from ace_tools import get_battery, get_weather, get_time, get_news, send_notification
from ace_memory import recall_all, get_history
from ace_tts import speak
from ace_agents import quick_agent
from datetime import datetime

GROQ_KEY = open(os.path.expanduser("~/ace/ace_server.py")).read().split('GROQ_API_KEY = "')[1].split('"')[0]

def get_mood_insight():
    facts = {f["key"]: f["value"] for f in recall_all()}
    mood = facts.get("last_mood", "neutral")
    topic = facts.get("last_topic", "general")
    return mood, topic

def generate_briefing():
    now = datetime.now()
    hour = now.hour
    
    # Greeting based on time
    if 5 <= hour < 12:
        greeting = "Good morning"
    elif 12 <= hour < 17:
        greeting = "Good afternoon"
    elif 17 <= hour < 21:
        greeting = "Good evening"
    else:
        greeting = "Still up"

    # Gather data
    battery = get_battery()
    weather = get_weather()
    news = get_news("india")
    time_now = get_time()
    mood, topic = get_mood_insight()

    # Ask NOVA for day prediction
    nova_insight = quick_agent(f"Based on weather {weather} and current events, what should Boss focus on today? 1 line only.")

    # Ask ARIA for motivation
    aria_motivation = quick_agent(f"Give Boss one powerful motivational line for today. Mood: {mood}. Make it sharp and cool.")

    # Build briefing script
    briefing_script = f"""{greeting}, Boss. ACE daily briefing initiated.

Time: {time_now}.

Battery at {battery.get('percentage')} percent. {'Recommend charging soon.' if battery.get('percentage', 100) < 30 else 'Power levels nominal.'}

Weather update: {weather}.

Top news: {news[0] if news else 'No updates.'}.

NOVA analysis: {nova_insight}.

ARIA says: {aria_motivation}.

All systems online. Ready when you are, Boss."""

    return briefing_script

def deliver_briefing():
    print("[ACE] Generating God Level briefing...")
    briefing = generate_briefing()
    
    # Send notification
    send_notification("ACE Daily Briefing", "Your briefing is ready, Boss.")
    
    # Speak it
    speak(briefing)
    print(f"\n[ACE BRIEFING]\n{briefing}")
    
    return briefing

def auto_briefing_loop():
    """Run in background — delivers briefing at 8 AM daily."""
    delivered_today = False
    while True:
        now = datetime.now()
        if now.hour == 8 and now.minute == 0 and not delivered_today:
            deliver_briefing()
            delivered_today = True
        if now.hour == 9:
            delivered_today = False
        time.sleep(30)

if __name__ == "__main__":
    # Test — immediate briefing
    deliver_briefing()
