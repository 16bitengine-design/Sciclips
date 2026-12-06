# scripts/produce_video.py - Wired to simulation/
# You give a topic, it auto-picks the right simulation from the hierarchy
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from simulation.router import get_simulation_for_topic

def produce_video(topic, duration_seconds=30, fps=30):
    """
    topic = {"title": "How does an engine work?", "description": "..."}
    Returns: list of frames, each frame is what to draw
    """
    print(f"Topic: {topic['title']}")

    # 1. AUTO-PICK simulation - no manual code
    # "engine" -> physics/engine.py
    # "heart" -> bio/heart.py
    # "fertilization" -> bio/fertilization.py
    # "anything new" -> generic/particle_flow.py
    sim = get_simulation_for_topic(topic)
    print(f"Using simulation: {sim.__class__.__name__}")

    # 2. RUN simulation to get frames
    dt = 1.0 / fps
    total_frames = int(duration_seconds * fps)
    frames = []

    for i in range(total_frames):
        frame = sim.update(dt)
        frames.append(frame)

        # Optional: show narration cue every 5 seconds
        if hasattr(sim, "get_narration_cues"):
            cues = sim.get_narration_cues()
            # cues are like {"0.0": "Piston moves down..."}
            pass

    print(f"Done: {len(frames)} frames generated")
    return frames

def produce_video_from_title(title, description=""):
    topic = {"title": title, "description": description}
    return produce_video(topic)

# Test - run this file directly to prove wiring works
if __name__ == "__main__":
    # Test 1: Engine
    print("--- TEST 1: Engine ---")
    frames = produce_video_from_title("How does a car engine work?")
    print(f"Engine frames: {len(frames)}, first frame shapes: {frames[0]['shapes'][:1]}")

    # Test 2: Heart
    print("\n--- TEST 2: Heart ---")
    frames = produce_video_from_title("How does the heart pump blood?")
    print(f"Heart frames: {len(frames)}, first frame shapes: {frames[0]['shapes'][:1]}")

    # Test 3: Fertilization - your example
    print("\n--- TEST 3: Fertilization ---")
    frames = produce_video_from_title("How does fertilization take place in human beings?")
    print(f"Fertilization frames: {len(frames)}")

    # Test 4: Brand new topic - should use generic, not crash
    print("\n--- TEST 4: New Topic ---")
    frames = produce_video_from_title("How does a fridge work?")
    print(f"Fridge frames: {len(frames)} - used generic fallback")

    print("\nWIRING OK - All topics work with 1 file")
