# OFFLINE narration - no API, no account, no internet
# Uses pyttsx3 (built-in system voices)
import pyttsx3
import os

NARRATION_TEXT = """
One egg is waiting.
Three hundred million sperm start the race.
The tube is long. Most get lost.
Only a few reach the egg.
One breaks through.
The egg locks. Game over for the rest.
One cell becomes two. Then four. Then many.
It travels to the uterus.
And a new life has begun.
Follow for more.
"""

OUT = "narration.wav"

def make():
    engine = pyttsx3.init()
    engine.setProperty('rate', 145)
    engine.setProperty('volume', 1.0)
    voices = engine.getProperty('voices')
    for v in voices:
        print(f"Voice found: {v.name} - {v.id}")
        if "David" in v.name or "Daniel" in v.name:
            engine.setProperty('voice', v.id)
            break
    if os.path.exists(OUT):
        os.remove(OUT)
    engine.save_to_file(NARRATION_TEXT, OUT)
    engine.runAndWait()
    print(f"DONE: {OUT} - offline, no API")

if __name__ == "__main__":
    make()
