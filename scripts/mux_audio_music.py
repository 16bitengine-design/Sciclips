# OFFLINE mux: Video + Narration + Generated Music
# No API, no account, no download
import subprocess
import os

VIDEO_IN = "fertilization_repo_only_90s.mp4"
NARRATION = "narration.wav"
MUSIC = "assets/music.wav"
VIDEO_OUT = "fertilization_final.mp4"
TEMP_MIX = "mixed_audio.wav"

def mux():
    for f in [VIDEO_IN, NARRATION, MUSIC]:
        if not os.path.exists(f):
            print(f"Missing {f}")
            return
    print("Mixing offline narration + generated music...")
    mix_cmd = [
        "ffmpeg", "-y",
        "-i", NARRATION,
        "-stream_loop", "-1", "-i", MUSIC,
        "-filter_complex",
        "[1:a]volume=0.18,atrim=0:90[music];"
        "[0:a]volume=1.0[voice];"
        "[voice][music]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[aout]",
        "-map", "[aout]",
        "-c:a", "pcm_s16le",
        TEMP_MIX
    ]
    subprocess.run(mix_cmd, check=True)
    mux_cmd = [
        "ffmpeg", "-y",
        "-i", VIDEO_IN,
        "-i", TEMP_MIX,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        VIDEO_OUT
    ]
    subprocess.run(mux_cmd, check=True)
    print(f"DONE: {VIDEO_OUT} - offline, no API, no copyright")

if __name__ == "__main__":
    mux()
