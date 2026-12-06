# OFFLINE narration - no API, no account, no internet
# Tries pyttsx3 -> espeak -> silent fallback (never fails build)
import os
import subprocess
import wave
import numpy as np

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
SR = 22050
DURATION = 90

def make_silent():
    print("Making silent fallback narration so build continues...")
    samples = np.zeros(int(SR * DURATION), dtype=np.int16)
    with wave.open(OUT, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(samples.tobytes())
    print(f"DONE: {OUT} - silent fallback")

def try_espeak():
    print("Trying espeak CLI...")
    # espeak writes wav directly, no Python driver needed
    cmd = ["espeak", "-s", "145", "-v", "en", "-w", OUT, NARRATION_TEXT]
    subprocess.run(cmd, check=True, timeout=60)
    if os.path.exists(OUT) and os.path.getsize(OUT) > 1000:
        print(f"DONE: {OUT} - via espeak")
        return True
    return False

def try_pyttsx3():
    print("Trying pyttsx3...")
    import pyttsx3
    engine = pyttsx3.init(driverName='espeak')
    engine.setProperty('rate', 145)
    engine.setProperty('volume', 1.0)
    if os.path.exists(OUT):
        os.remove(OUT)
    engine.save_to_file(NARRATION_TEXT, OUT)
    engine.runAndWait()
    if os.path.exists(OUT) and os.path.getsize(OUT) > 1000:
        print(f"DONE: {OUT} - via pyttsx3")
        return True
    return False

def make():
    # Try 1: pyttsx3
    try:
        if try_pyttsx3():
            return
    except Exception as e:
        print(f"pyttsx3 failed: {e}")
    # Try 2: espeak CLI (most reliable on GitHub)
    try:
        if try_espeak():
            return
    except Exception as e:
        print(f"espeak failed: {e}")
    # Try 3: never fail build
    make_silent()

if __name__ == "__main__":
    make()
