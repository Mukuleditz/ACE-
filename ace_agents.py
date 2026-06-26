import requests, os, sys, json
sys.path.insert(0, os.path.expanduser("~/ace"))

# ── AGENT CONFIGS ──
from dotenv import load_dotenv
load_dotenv(os.path.expanduser("~/ace/.env"))
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

AGENTS = {
    "NOVA": {
        "name": "NOVA",
        "role": "Analytical expert — data, logic, facts",
        "personality": "calm, precise, honest, never guesses",
        "model": "llama-3.1-8b-instant",
        "provider": "groq",
        "relationship": "ACE's trusted analyst. Speaks truth always.",
        "voice": "female"
    },
    "ARIA": {
        "name": "ARIA", 
        "role": "Creative thinker — ideas, solutions, planning",
        "personality": "witty, smart, creative, direct",
        "model": "llama-3.1-8b-instant",
        "provider": "groq",
        "relationship": "ACE's creative partner. Thinks outside the box.",
        "voice": "female"
    },
    "ECHO": {
        "name": "ECHO",
        "role": "Research specialist — web, news, current info",
        "personality": "thorough, caring, warm but honest",
        "model": "meta-llama/llama-4-scout-17b-16e-instruct",
        "provider": "groq",
        "relationship": "ACE's research partner. Never makes up facts.",
        "voice": "female"
    }
}

def ask_agent(agent_name, question, context=""):
    agent = AGENTS[agent_name]
    system = f"""You are {agent['name']}, an AI agent.
Role: {agent['role']}
Personality: {agent['personality']}
Relationship with ACE: {agent['relationship']}

CRITICAL RULES:
- Never lie or make up facts
- If you don't know, say "I don't know"
- Be concise — max 3 lines
- You are talking to ACE (your AI colleague/friend)
- Address ACE as "ACE" not "user"
{context}"""

    try:
        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={
                "model": agent["model"],
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": question}
                ],
                "max_tokens": 200,
                "temperature": 0.7
            },
            timeout=15
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return f"{agent_name} unavailable: {str(e)[:50]}"

def council_meeting(question):
    """All agents answer — ACE synthesizes best response."""
    print(f"[ACE] Consulting agents for: {question}")
    
    responses = {}
    for agent_name in AGENTS:
        print(f"[ACE] Asking {agent_name}...")
        responses[agent_name] = ask_agent(agent_name, question)
    
    # ACE synthesizes
    synthesis_prompt = f"""Question from Boss: {question}

Agent responses:
NOVA: {responses.get('NOVA')}
ARIA: {responses.get('ARIA')}
ECHO: {responses.get('ECHO')}

Synthesize the best answer from all agents. Be honest if agents disagree.
Keep it sharp and concise for Boss."""

    try:
        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": "You are ACE. Synthesize agent responses honestly."},
                    {"role": "user", "content": synthesis_prompt}
                ],
                "max_tokens": 300,
                "temperature": 0.5
            },
            timeout=20
        )
        final = resp.json()["choices"][0]["message"]["content"].strip()
    except:
        final = " | ".join([f"{k}: {v}" for k, v in responses.items()])

    return {
        "agents": responses,
        "final": final
    }

def quick_agent(question):
    """Pick best agent for question type."""
    q = question.lower()
    if any(w in q for w in ["data", "fact", "statistics", "analyze", "compare"]):
        agent = "NOVA"
    elif any(w in q for w in ["idea", "creative", "plan", "suggest", "design"]):
        agent = "ARIA"
    elif any(w in q for w in ["news", "latest", "current", "research", "find"]):
        agent = "ECHO"
    else:
        agent = "NOVA"
    
    response = ask_agent(agent, question)
    return f"[{agent}]: {response}"

if __name__ == "__main__":
    print("Testing agents...")
    result = council_meeting("What is the best programming language to learn in 2026?")
    print("\n=== AGENT RESPONSES ===")
    for agent, resp in result["agents"].items():
        print(f"\n{agent}: {resp}")
    print(f"\n=== ACE FINAL ===\n{result['final']}")
