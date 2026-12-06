# OFFLINE royalty-free music - generated in Python, no download, no account
# Soft ambient chords - C - Am - F - G - safe for TikTok/YouTube
import numpy as np
import wave
import os

OUT = "assets/music.wav"
DURATION = 90
SR = 44100

CHORDS = [
    [261.63, 329.63, 392.00],
    [220.00, 261.63, 329.63],
    [174.61, 220.00, 261.63],
    [196.00, 246.94, 293.66],
]

def soft_tone(freq, length, sr, volume=0.15):
    t = np.linspace(0, length, int(sr * length), endpoint=False)
    sig = np.sin(2 * np.pi * freq * t) * 0.6
    sig += np.sin(2 * np.pi * freq * 2 * t) * 0.2
    sig += np.sin(2 * np.pi * freq * 3 * t) * 0.05
    fade = int(sr * 0.3)
    sig[:fade] *= np.linspace(0, 1, fade)
    sig[-fade:] *= np.linspace(1, 0, fade)
    return sig * volume

def make():
    total_samples = int(SR * DURATION)
    music = np.zeros(total_samples)
    chord_len = 7.5
    pos = 0
    chord_idx = 0
    while pos < total_samples:
        chord = CHORDS[chord_idx % len(CHORDS)]
        chord_idx += 1
        for freq in chord:
            tone = soft_tone(freq, chord_len, SR, volume=0.12)
            end = min(pos + len(tone), total_samples)
            music[pos:end] += tone[:end-pos]
        melody_notes = [523.25, 587.33, 659.25, 783.99, 880.00]
        note = melody_notes[np.random.randint(0, len(melody_notes))]
        tone = soft_tone(note, 2.0, SR, volume=0.06)
        start = pos + int(SR * 2)
        end = min(start + len(tone), total_samples)
        if start < total_samples:
            music[start:end] += tone[:end-start]
        pos += int(SR * chord_len)
    music = music / np.max(np.abs(music)) * 0.5
    music = np.convolve(music, np.ones(50)/50, mode='same')
    pcm = (music * 32767).astype(np.int16)
    with wave.open(OUT, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"DONE: {OUT} - 100% yours, no copyright, no download")

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    np.random.seed(42)
    make()
