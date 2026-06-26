import subprocess, os, asyncio
import edge_tts

VOICE = "en-GB-RyanNeural"
AUDIO = os.path.expanduser("~/ace/reply.mp3")

async def _speak(text):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(AUDIO)

def speak(text):
    text = text.replace("ACE", "Ace")
    try:
        asyncio.run(_speak(text))
        subprocess.run(["termux-media-player", "play", AUDIO])
    except Exception as e:
        print(f"TTS Error: {e}")

if __name__ == "__main__":
    speak("I am Ace, your Adaptive Cognitive Engine. Online and ready, Boss.")
