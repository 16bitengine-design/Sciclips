import sys
import os
import cv2
import numpy as np
import math

base = os.path.join(
    os.path.dirname(__file__),
    ".."
)
sys.path.insert(0, base)

from simulation.router import get_simulation_for_topic

W = 720
H = 1280
FPS = 30
VIDEO_DURATION = 90
SEO_TITLE = "One Sperm Wins Against 300 Million | How Life Begins"

# NARRATION SCRIPT - Same simple style as Bridge / Ship / Solar
# One idea per scene, simple words, label on screen
# Format: (start, end, timestamp, caption, label)
SCENES = [
    (0, 8, "START", "If you drop 1 sperm in water, it swims.", "1 SPERM"),
    (8, 16, "THE RACE", "But here there are 300 MILLION.", "300 MILLION!"),
    (16, 24, "FALLOPIAN TUBE", "They must swim up a long tube.", "FALLOPIAN TUBE"),
    (24, 34, "MOST DIE", "Most get lost. Most run out of energy.", "MOST DIE!"),
    (34, 44, "THE EGG", "At the end waits ONE egg.", "THE EGG"),
    (44, 54, "COLLISION!", "One sperm hits it. It breaks through.", "COLLISION!"),
    (54, 64, "LOCKED!", "The egg LOCKS. No one else can enter.", "LOCKED!"),
    (64, 76, "CELL DIVISION", "1 cell becomes 2. 2 become 4. 4 become 8.", "DIVIDING!"),
    (76, 90, "BABY", "9 months later... a baby.", "A BABY!"),
]

def get_scene(t):
    for s in SCENES:
        if s[0] <= t < s[1]:
            return s
    return SCENES[-1]

def bg(img, top, bottom):
    for y in range(H):
        r = y / H
        b = int(top[0] + (bottom[0] - top[0]) * r)
        g = int(top[1] + (bottom[1] - top[1]) * r)
        r2 = int(top[2] + (bottom[2] - top[2]) * r)
        img[y, :] = (b, g, r2)
    return img

def draw_label(img, text, x, y, color=(255, 255, 0)):
    # Big label like in examples - yellow, bold, with black outline
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 4)
    cv2.putText(img, text, (x + 3, y + 3), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 6)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 4)
    return y + 50

def draw_caption(img, text):
    # Bottom caption - simple, readable, like examples
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.75, 3)
    # Wrap if too long
    if tw > W - 60:
        # Split into 2 lines
        words = text.split(" ")
        mid = len(words) // 2
        line1 = " ".join(words[:mid])
        line2 = " ".join(words[mid:])
        for i, line in enumerate([line1, line2]):
            (tw2, th2), _ = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 0.75, 3)
            x2 = (W - tw2) // 2
            y2 = H - 220 + i * 40
            cv2.rectangle(img, (x2 - 15, y2 - th2 - 10), (x2 + tw2 + 15, y2 + 10), (0, 0, 0), -1)
            cv2.putText(img, line, (x2, y2), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 3)
    else:
        x = (W - tw) // 2
        y = H - 180
        cv2.rectangle(img, (x - 15, y - th - 10), (x + tw + 15, y + 10), (0, 0, 0), -1)
        cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 3)

def draw_timestamp(img, text):
    # Top-left timestamp like documentary
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
    cv2.rectangle(img, (15, 15), (15 + tw + 30, 15 + th + 25), (0, 0, 0), -1)
    cv2.rectangle(img, (15, 15), (15 + tw + 30, 15 + th + 25), (255, 200, 100), 2)
    cv2.putText(img, text, (30, 15 + th + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

def draw_sperm_simple(img, x, y, t, idx=0):
    # Simple, clear sperm - like examples: white head + wavy tail
    pts = []
    for i in range(25):
        tx = x - i * 5
        ty = y + int(math.sin(t * 12 + idx + i * 0.4) * 6)
        pts.append((tx, ty))
    pts = np.array(pts, dtype=np.int32)
    cv2.polylines(img, [pts], False, (255, 255, 255), 3)
    cv2.ellipse(img, (x + 20, y), (16, 9), 0, 0, 360, (255, 255, 255), -1)
    cv2.ellipse(img, (x + 28, y), (7, 6), 0, 0, 360, (180, 220, 255), -1)

def draw_egg_simple(img, x, y, t):
    # Simple, clear egg - big pink circle, thick ring
    cv2.circle(img, (x, y), 160, (220, 180, 210), -1)
    cv2.circle(img, (x, y), 150, (235, 165, 195), -1)
    cv2.circle(img, (x, y), 40, (255, 230, 240), -1)
    cv2.circle(img, (x, y), 25, (220, 150, 190), -1)
    cv2.ellipse(img, (x - 50, y - 60), (35, 18), -30, 0, 360, (255, 240, 250), -1)

def draw_tube(img, t):
    # Simple tube - two walls, like bridge video
    for x in range(W):
        wave = int(math.sin(x * 0.01 + t * 2) * 10)
        cv2.circle(img, (x, 280 + wave), 40, (160, 90, 120), -1)
        cv2.circle(img, (x, 980 + wave), 40, (160, 90, 120), -1)
    cv2.putText(img, "FALLOPIAN TUBE", (210, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

def draw_frame(t, progress):
    start, end, timestamp, caption, label = get_scene(t)
    idx = SCENES.index((start, end, timestamp, caption, label))
    img = np.zeros((H, W, 3), dtype=np.uint8)
    # Background per scene - simple, clean
    if idx <= 3:
        img = bg(img, (40, 20, 60), (70, 35, 90))
    elif idx <= 6:
        img = bg(img, (50, 25, 70), (80, 40, 95))
    else:
        img = bg(img, (45, 30, 65), (75, 40, 85))
    # SCENE 0: 1 sperm in water - simple
    if idx == 0:
        draw_sperm_simple(img, 360, 650, t, 0)
        draw_label(img, "1 SPERM", 260, 350, (255, 255, 255))
        cv2.putText(img, "It swims...", (280, 950), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    # SCENE 1: 300 MILLION - crowd
    elif idx == 1:
        for i in range(25):
            x = (i * 89) % W
            y = 350 + (i * 67) % 600
            draw_sperm_simple(img, x, y, t, i)
        draw_label(img, "300 MILLION!", 180, 250, (255, 255, 0))
        cv2.putText(img, "A crowd!", (280, 1100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    # SCENE 2: Tube - swimming left to right
    elif idx == 2:
        draw_tube(img, t)
        for i in range(8):
            prog = (t - 16) / 8
            x = int(-50 + prog * (W + 100) + i * 20)
            x = x % (W + 200) - 100
            y = 500 + i * 70
            draw_sperm_simple(img, x, y, t, i)
        cv2.putText(img, "START ->", (20, 650), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        cv2.putText(img, "-> EGG", (W - 130, 650), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 100, 200), 2)
        draw_label(img, "THE RACE", 250, 250, (255, 255, 0))
    # SCENE 3: Most die - X marks
    elif idx == 3:
        draw_tube(img, t)
        for i in range(6):
            x = 100 + i * 100
            y = 500 + (i % 2) * 150
            if i < 2:
                draw_sperm_simple(img, x, y, t, i)
            else:
                # Dead sperm - X
                cv2.putText(img, "X", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 0, 0), 4)
                cv2.putText(img, "TIRED", (x - 20, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        draw_label(img, "MOST DIE!", 220, 250, (255, 0, 0))
    # SCENE 4: The Egg waiting
    elif idx == 4:
        draw_egg_simple(img, 360, 650, t)
        draw_label(img, "THE EGG", 260, 300, (255, 255, 255))
        cv2.putText(img, "Waiting...", (280, 1050), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    # SCENE 5: Collision
    elif idx == 5:
        draw_egg_simple(img, 480, 650, t)
        prog = (t - 34) / 10
        sx = int(50 + prog * 300)
        sy = 650
        draw_sperm_simple(img, sx, sy, t, 0)
        if prog > 0.85:
            # Flash
            cv2.circle(img, (380, 650), 60, (255, 255, 0), -1)
            cv2.circle(img, (380, 650), 100, (255, 255, 255), 3)
            draw_label(img, "COLLISION!", 180, 300, (255, 255, 0))
        else:
            draw_label(img, "ONE HITS IT!", 180, 300, (255, 255, 255))
    # SCENE 6: Locked
    elif idx == 6:
        draw_egg_simple(img, 360, 650, t)
        # Lock icon - circle + lock
        cv2.circle(img, (360, 650), 180, (255, 220, 100), 4)
        cv2.rectangle(img, (330, 650), (390, 700), (255, 220, 100), -1)
        cv2.circle(img, (360, 640), 25, (255, 220, 100), 4)
        # Other sperms bounced
        for i in range(3):
            x = 80 + i * 60
            y = 250 + i * 80
            cv2.putText(img, "X", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 0, 0), 3)
        draw_label(img, "LOCKED!", 260, 300, (255, 255, 0))
        cv2.putText(img, "No one else can enter", (180, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    # SCENE 7: Division
    elif idx == 7:
        draw_egg_simple(img, 360, 650, t)
        stage = int((t - 64) / 3)
        if stage < 1:
            count = 1
            pos = [(0, 0)]
        elif stage < 2:
            count = 2
            pos = [(-45, 0), (45, 0)]
        elif stage < 3:
            count = 4
            pos = [(-45, -45), (45, -45), (-45, 45), (45, 45)]
        else:
            count = 8
            pos = [(-60, -60), (0, -60), (60, -60), (-60, 0), (60, 0), (-60, 60), (0, 60), (60, 60)]
        for (ox, oy) in pos:
            r = 45 if count <= 2 else 32 if count == 4 else 24
            cv2.circle(img, (360 + ox, 650 + oy), r, (255, 230, 240), -1)
            cv2.circle(img, (360 + ox, 650 + oy), r, (220, 170, 200), 2)
        draw_label(img, f"{count} CELLS!", 250, 300, (255, 255, 0))
    # SCENE 8: Baby
    elif idx == 8:
        prog = (t - 76) / 14
        cx = 360
        cy = 650
        # Womb
        cv2.circle(img, (cx, cy), 260, (200, 140, 170), -1)
        cv2.circle(img, (cx, cy), 240, (230, 170, 200), -1)
        if prog < 0.3:
            cv2.circle(img, (cx, cy), 20, (255, 200, 220), -1)
            draw_label(img, "WEEK 4", 260, 300, (255, 255, 255))
            cv2.putText(img, "Tiny as a seed", (220, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        elif prog < 0.6:
            cv2.ellipse(img, (cx, cy), (50, 80), 0, 0, 360, (255, 210, 230), -1)
            cv2.circle(img, (cx, cy - 60), 35, (255, 220, 235), -1)
            draw_label(img, "WEEK 12", 250, 300, (255, 255, 255))
            cv2.putText(img, "Fingers + toes", (230, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        elif prog < 0.85:
            cv2.ellipse(img, (cx, cy), (80, 120), 20, 0, 360, (255, 210, 230), -1)
            cv2.circle(img, (cx - 20, cy - 90), 50, (255, 220, 235), -1)
            draw_label(img, "WEEK 24", 250, 300, (255, 255, 255))
            cv2.putText(img, "Can hear you", (230, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        else:
            cv2.ellipse(img, (cx, cy), (110, 140), 0, 0, 360, (255, 220, 210), -1)
            cv2.circle(img, (cx, cy - 60), 90, (255, 230, 220), -1)
            cv2.ellipse(img, (cx - 35, cy - 60), (18, 8), 0, 180, 360, (50, 50, 50), 3)
            cv2.ellipse(img, (cx + 35, cy - 60), (18, 8), 0, 180, 360, (50, 50, 50), 3)
            cv2.ellipse(img, (cx, cy - 20), (30, 18), 0, 0, 180, (200, 100, 120), 4)
            draw_label(img, "WEEK 40 - BABY!", 150, 300, (255, 255, 0))
            cv2.putText(img, "From 1 cell to a baby!", (180, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        if progress > 0.92:
            cv2.putText(img, "FOLLOW FOR MORE!", (140, H - 280), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 0), 4)
    draw_timestamp(img, timestamp)
    draw_caption(img, caption)
    # Progress bar
    bar_y = H - 90
    cv2.rectangle(img, (40, bar_y), (W - 40, bar_y + 10), (60, 50, 70), -1)
    fill = int((W - 80) * progress)
    cv2.rectangle(img, (40, bar_y), (40 + fill, bar_y + 10), (180, 120, 220), -1)
    return img

def render_mp4(title, out="output.mp4", duration=VIDEO_DURATION):
    if duration < 60:
        duration = 60
    if duration > 180:
        duration = 180
    topic = {'title': title, 'description': ""}
    sim = get_simulation_for_topic(topic)
    print("SEO Title:", SEO_TITLE)
    print("Style: Simple + Clear - like Bridge / Ship / Solar")
    print("Duration:", duration, "seconds")
    writer = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))
    total = int(duration * FPS)
    for i in range(total):
        t = i / FPS
        progress = i / total
        img = draw_frame(t, progress)
        writer.write(img)
        if i % 500 == 0:
            print(f"Frame {i}/{total} - {int(t)}s - {get_scene(t)[2]}")
    writer.release()
    print("Saved:", out)
    return out

if __name__ == "__main__":
    render_mp4(
        "How does fertilization take place?",
        "fertilization_simple_90s.mp4",
        VIDEO_DURATION
    )
    print("SIMPLE STYLE MP4 OK")
    print("SEO Title:", SEO_TITLE)
