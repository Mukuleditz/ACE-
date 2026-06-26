import requests, os, sys

BASE = "http://localhost:5000"

def chat(msg):
    try:
        r = requests.post(f"{BASE}/chat",
            json={"message": msg},
            headers={"Content-Type": "application/json"},
            timeout=30)
        return r.json().get("reply", "Error")
    except Exception as e:
        return f"Error: {e}"

os.system("clear")
print("╔══════════════════════════════╗")
print("║   ACE — Adaptive Cognitive   ║")
print("║        Engine  v1.0          ║")
print("╚══════════════════════════════╝")
print("Type 'exit' to quit\n")

while True:
    try:
        user = input("You: ").strip()
        if not user:
            continue
        if user.lower() == "exit":
            print("ACE: Signing off, Boss.")
            break
        reply = chat(user)
        print(f"ACE: {reply}\n")
    except KeyboardInterrupt:
        print("\nACE: Signing off, Boss.")
        break
