import sys
import os

# Go up one folder to find simulation/
base = os.path.join(
    os.path.dirname(__file__),
    ".."
)
sys.path.insert(0, base)

from simulation.router import get_simulation_for_topic

def produce_video(topic, duration=30, fps=30):
    print("Topic:", topic['title'])
    sim = get_simulation_for_topic(topic)
    print("Using:", sim.__class__.__name__)
    dt = 1.0 / fps
    total = int(duration * fps)
    frames = []
    for i in range(total):
        frame = sim.update(dt)
        frames.append(frame)
    print("Done:", len(frames), "frames")
    return frames

def produce_video_from_title(title, desc=""):
    topic = {}
    topic['title'] = title
    topic['description'] = desc
    return produce_video(topic)

if __name__ == "__main__":
    print("--- TEST 1: Engine ---")
    f1 = produce_video_from_title(
        "How does a car engine work?"
    )
    print("Engine frames:", len(f1))

    print("--- TEST 2: Heart ---")
    f2 = produce_video_from_title(
        "How does the heart pump blood?"
    )
    print("Heart frames:", len(f2))

    print("--- TEST 3: Fertilization ---")
    f3 = produce_video_from_title(
        "How does fertilization take place?"
    )
    print("Fertilization frames:", len(f3))

    print("--- TEST 4: New Topic ---")
    f4 = produce_video_from_title(
        "How does a fridge work?"
    )
    print("Fridge frames:", len(f4))

    print("WIRING OK")
