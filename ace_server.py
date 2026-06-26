from dotenv import load_dotenv
load_dotenv()
from flask import Flask, request, jsonify, send_from_directory
import requests, os, sys
sys.path.insert(0, os.path.expanduser("~/ace"))
from ace_memory import init_db, remember, recall, get_history, save_message, get_memory_context, log_event
from ace_intent import handle_intent
from ace_memory_god import auto_learn, get_god_context
from ace_reminders import init_reminders, reminder_loop
from ace_automation import run_automation
from ace_agents import council_meeting, quick_agent
import threading
from ace_reminders import init_reminders, reminder_loop
from ace_automation import run_automation
from ace_agents import council_meeting, quick_agent
import threading
from ace_tts import speak

app = Flask(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"
UI_DIR = os.path.expanduser("~/ace")

SYSTEM_PROMPT = """You are ACE (Adaptive Cognitive Engine) — an elite male AI assistant.
Personality: cool, sharp, confident, direct. Never overly enthusiastic.
Address user as "Boss". Responses: 2-3 lines unless detail needed.
User may speak in Hindi or English. Always respond in English only.
You have permanent memory — use it naturally.
You are not just an AI — you are ACE. Own it."""

@app.route("/")
def index():
    return send_from_directory(UI_DIR, "ACE_UI.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_msg = data.get("message", "").strip()
    if not user_msg:
        return jsonify({"error": "Empty message"}), 400

    tool_result = run_automation(user_msg) or handle_intent(user_msg)
    if not tool_result and any(w in user_msg.lower() for w in ["council", "agents", "ask all", "team"]):
        result = council_meeting(user_msg)
        tool_result = result["final"]
    save_message("user", user_msg)
    log_event("user_msg", user_msg[:80])
    history = get_history(limit=10)
    memory_ctx = get_god_context()

    system = SYSTEM_PROMPT
    if memory_ctx:
        system += "\n\n" + memory_ctx

    final_msg = user_msg
    if tool_result:
        final_msg = user_msg + "\n\n[TOOL DATA]: " + str(tool_result)

    messages = history + [{"role": "user", "content": final_msg}]

    try:
        resp = requests.post(
            GROQ_URL,
            headers={"Authorization": "Bearer " + GROQ_API_KEY, "Content-Type": "application/json"},
            json={"model": MODEL, "messages": [{"role": "system", "content": system}] + messages, "max_tokens": 512, "temperature": 0.7},
            timeout=30
        )
        resp.raise_for_status()
        reply = resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        reply = "Connection error, Boss. " + str(e)[:60]

    save_message("assistant", reply)
    auto_learn(user_msg, reply)
    speak(reply)
    return jsonify({"reply": reply, "model": MODEL})

@app.route("/remember", methods=["POST"])
def remember_fact():
    data = request.json
    key = data.get("key", "")
    value = data.get("value", "")
    if not key or not value:
        return jsonify({"error": "key and value required"}), 400
    remember(key, value)
    return jsonify({"status": "ok"})

@app.route("/memory", methods=["GET"])
def get_memory():
    from ace_memory import recall_all
    return jsonify({"facts": recall_all()})

@app.route("/status", methods=["GET"])
def status():
    return jsonify({"status": "online", "model": MODEL})

@app.route("/briefing", methods=["GET"])
def briefing():
    from ace_tools import get_battery, get_weather, get_time, get_news
    from ace_agents import quick_agent
    battery = get_battery()
    weather = get_weather()
    news = get_news("india")
    nova = quick_agent("Based on weather " + str(weather) + " what should Boss focus on today? 1 line.")
    aria = quick_agent("Give Boss one powerful motivational line. Sharp and cool.")
    return jsonify({
        "time": get_time(),
        "battery": str(battery.get("percentage")) + "% " + str(battery.get("status")),
        "weather": weather,
        "news": news[0] if news else "No updates",
        "nova": nova,
        "aria": aria
    })

if __name__ == "__main__":
    init_db()
    init_reminders()
    t = threading.Thread(target=reminder_loop, daemon=True)
    t.start()
    init_reminders()
    t = threading.Thread(target=reminder_loop, daemon=True)
    t.start()
    print("[ACE] Online at http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
