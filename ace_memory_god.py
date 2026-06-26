import sqlite3, json, os
from datetime import datetime, timedelta
from ace_memory import _conn, remember, recall, recall_all

# ── AUTO LEARN FROM CONVERSATION ──
def auto_learn(user_msg, ace_reply):
    """ACE automatically learns facts from conversation."""
    msg_lower = user_msg.lower()
    
    # Learn user's name
    for phrase in ["mera naam", "my name is", "main hoon", "i am"]:
        if phrase in msg_lower:
            words = user_msg.split()
            for i, w in enumerate(words):
                if phrase.split()[-1] in w.lower() and i+1 < len(words):
                    remember("user_name", words[i+1])
                    break

    # Learn location
    for phrase in ["main rahta hoon", "i live in", "meri city", "my city"]:
        if phrase in msg_lower:
            words = user_msg.split()
            for i, w in enumerate(words):
                if phrase.split()[-1] in w.lower() and i+1 < len(words):
                    remember("user_city", words[i+1])
                    break

    # Learn preferences
    if any(w in msg_lower for w in ["mujhe pasand", "i like", "i love", "favourite"]):
        remember("last_preference", user_msg[:100])

    # Learn mood
    if any(w in msg_lower for w in ["tired", "thaka", "stressed", "bored", "happy", "sad", "khush"]):
        for mood in ["tired", "thaka", "stressed", "bored", "happy", "sad", "khush"]:
            if mood in msg_lower:
                remember("last_mood", mood)
                break

    # Track topics
    topics = []
    keywords = {
        "tech": ["code", "python", "server", "app", "software"],
        "health": ["doctor", "medicine", "health", "exercise", "gym"],
        "finance": ["money", "paise", "bank", "invest", "rupee"],
        "entertainment": ["movie", "song", "music", "game", "play"]
    }
    for topic, words in keywords.items():
        if any(w in msg_lower for w in words):
            topics.append(topic)
    if topics:
        remember("last_topic", topics[0])

# ── PATTERN DETECTION ──
def detect_patterns():
    """Detect usage patterns from conversation history."""
    with _conn() as c:
        rows = c.execute(
            "SELECT content, timestamp FROM conversations WHERE role='user' ORDER BY id DESC LIMIT 50"
        ).fetchall()
    
    if not rows:
        return {}

    patterns = {}
    
    # Time pattern
    hours = []
    for _, ts in rows:
        try:
            h = datetime.fromisoformat(ts).hour
            hours.append(h)
        except:
            pass
    
    if hours:
        avg_hour = sum(hours) // len(hours)
        if 6 <= avg_hour < 12:
            patterns["active_time"] = "morning"
        elif 12 <= avg_hour < 17:
            patterns["active_time"] = "afternoon"
        elif 17 <= avg_hour < 21:
            patterns["active_time"] = "evening"
        else:
            patterns["active_time"] = "night"

    # Frequency
    patterns["total_messages"] = len(rows)
    
    return patterns

# ── PROACTIVE SUGGESTIONS ──
def get_proactive_suggestion():
    """ACE proactively suggests based on patterns."""
    patterns = detect_patterns()
    facts = {f["key"]: f["value"] for f in recall_all()}
    suggestions = []

    active_time = patterns.get("active_time", "")
    current_hour = datetime.now().hour

    if active_time == "morning" and 6 <= current_hour < 9:
        suggestions.append("Good morning Boss. Ready for today's briefing?")
    
    if active_time == "night" and current_hour >= 23:
        suggestions.append("Boss, it's late. Rest mode activate karoon?")

    mood = facts.get("last_mood", "")
    if mood in ["tired", "thaka", "stressed"]:
        suggestions.append("Boss, aap thake hue lag rahe ho. Kuch light task karein?")

    return suggestions[0] if suggestions else None

# ── GOD LEVEL CONTEXT ──
def get_god_context():
    """Full context for ACE — memory + patterns + suggestions."""
    facts = recall_all()
    patterns = detect_patterns()
    suggestion = get_proactive_suggestion()

    lines = ["[GOD MEMORY]"]
    
    for f in facts[:20]:
        lines.append(f"  {f['key']}: {f['value']}")
    
    if patterns:
        lines.append(f"[PATTERNS]")
        for k, v in patterns.items():
            lines.append(f"  {k}: {v}")
    
    if suggestion:
        lines.append(f"[PROACTIVE]: {suggestion}")

    return "\n".join(lines)

if __name__ == "__main__":
    print(get_god_context())
    print(detect_patterns())
