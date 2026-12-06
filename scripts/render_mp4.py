import sys
import os
import cv2
import numpy as np
import math

base = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, base)
from simulation.router import get_simulation_for_topic

W = 720
H = 1280
FPS = 30
VIDEO_DURATION = 90
SEO_TITLE = "One Sperm Wins Against 300 Million | How Life Begins"

# FIXED TIMELINE - no duplicate labels, no long waiting
SCENES = [
    (0, 7, "START", "If you drop 1 sperm in water, it swims.", "1 SPERM"),
    (7, 14, "THE RACE", "But here there are 300 MILLION.", "300 MILLION!"),
    (14, 24, "FALLOPIAN TUBE", "They must swim up a long tube.", "THE RACE"),
    (24, 33, "MOST DIE", "Most get lost. Most run out of energy.", "MOST DIE!"),
    (33, 41, "THE EGG", "At the end waits ONE egg.", "THE EGG"),
    (41, 51, "COLLISION!", "One sperm hits it. It breaks through.", "COLLISION!"),
    (51, 60, "LOCKED!", "The egg LOCKS. No one else can enter.", "LOCKED!"),
    (60, 74, "CELL DIVISION", "1 cell becomes 2. 2 become 4. 4 become 8.", "DIVIDING!"),
    (74, 90, "BABY", "9 months later... a baby.", "A BABY!"),
]

def get_scene(t):
    for s in SCENES:
        if s[0] <= t < s[1]:
            return s
    return SCENES[-1]

def bg_gradient(img, c1, c2):
    for y in range(H):
        r = y / H
        b = int(c1[0] + (c2[0] - c1[0]) * r)
        g = int(c1[1] + (c2[1] - c1[1]) * r)
        rr = int(c1[2] + (c2[2] - c1[2]) * r)
        img[y, :] = (b, g, rr)
    return img

def draw_label(img, text, y, color=(255, 255, 0)):
    # FIX: Always yellow, always centered, one label only
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1.1, 5)
    x = (W - tw) // 2
    cv2.putText(img, text, (x + 4, y + 4), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 0), 7)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.1, color, 5)
    return y

def draw_caption(img, text):
    # FIX: One caption line, never truncated, never overlapping
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    if tw > W - 80:
        # Split into 2 lines cleanly
        words = text.split(" ")
        mid = len(words) // 2
        l1 = " ".join(words[:mid])
        l2 = " ".join(words[mid:])
        for i, line in enumerate([l1, l2]):
            (tw2, th2), _ = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
            x2 = (W - tw2) // 2
            y2 = H - 210 + i * 38
            cv2.rectangle(img, (x2 - 14, y2 - th2 - 10), (x2 + tw2 + 14, y2 + 10), (0, 0, 0), -1)
            cv2.putText(img, line, (x2, y2), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    else:
        x = (W - tw) // 2
        y = H - 180
        cv2.rectangle(img, (x - 14, y - th - 10), (x + tw + 14, y + 10), (0, 0, 0), -1)
        cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

def draw_timestamp(img, text):
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
    cv2.rectangle(img, (15, 15), (15 + tw + 30, 15 + th + 25), (0, 0, 0), -1)
    cv2.rectangle(img, (15, 15), (15 + tw + 30, 15 + th + 25), (255, 200, 100), 2)
    cv2.putText(img, text, (30, 15 + th + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

def draw_sperm_big(img, x, y, t, idx=0, scale=1.0):
    # FIX: Bigger, clearer, always facing right
    tail_len = int(35 * scale)
    pts = []
    for i in range(28):
        tx = int(x - i * 5 * scale)
        ty = int(y + math.sin(t * 12 + idx + i * 0.4) * 7 * scale)
        pts.append((tx, ty))
    pts = np.array(pts, dtype=np.int32)
    cv2.polylines(img, [pts], False, (255, 255, 255), int(4 * scale))
    # Head - white oval, bigger
    cv2.ellipse(img, (x + int(22 * scale), y), (int(20 * scale), int(12 * scale)), 0, 0, 360, (255, 255, 255), -1)
    cv2.ellipse(img, (x + int(30 * scale), y), (int(9 * scale), int(7 * scale)), 0, 0, 360, (180, 220, 255), -1)

def draw_egg_good(img, x, y, t):
    # FIX: Pink gradient egg, not flat purple, with nucleus
    cv2.circle(img, (x, y), 175, (190, 130, 180), -1)
    cv2.circle(img, (x, y), 165, (225, 170, 200), -1)
    cv2.circle(img, (x, y), 150, (245, 190, 215), -1)
    cv2.ellipse(img, (x - 55, y - 70), (40, 22), -30, 0, 360, (255, 240, 250), -1)
    cv2.circle(img, (x, y), 48, (255, 235, 245), -1)
    cv2.circle(img, (x, y), 30, (230, 160, 195), -1)
    cv2.circle(img, (x, y), 175, (255, 255, 255), 3)

def draw_tube_thick(img, t):
    # FIX: Thick tube walls, clearly a tube
    for x in range(0, W, 10):
        wave = int(math.sin(x * 0.01 + t * 2) * 8)
        cv2.circle(img, (x, 300 + wave), 55, (170, 95, 130), -1)
        cv2.circle(img, (x, 300 + wave + 15), 35, (200, 130, 160), -1)
        cv2.circle(img, (x, 970 + wave), 55, (170, 95, 130), -1)
        cv2.circle(img, (x, 970 + wave - 15), 35, (200, 130, 160), -1)

def draw_frame(t, progress):
    start, end, timestamp, caption, label = get_scene(t)
    idx = SCENES.index((start, end, timestamp, caption, label))
    img = np.zeros((H, W, 3), dtype=np.uint8)
    # Warm background with depth
    img = bg_gradient(img, (70, 30, 80), (45, 20, 60))
    # SCENE 0: 1 sperm swimming LEFT to RIGHT
    if idx == 0:
        prog = (t - 0) / 7
        x = int(80 + prog * 560)
        y = 650 + int(math.sin(t * 3) * 20)
        draw_sperm_big(img, x, y, t, 0, scale=1.6)
        # Water waves
        for i in range(5):
            cv2.ellipse(img, (100 + i * 130, 950), (60, 12), 0, 0, 360, (100, 60, 110), 2)
        draw_label(img, "1 SPERM", 320)
    # SCENE 1: 300M all swimming right, no cut-off
    elif idx == 1:
        for i in range(18):
            # Grid, fully inside screen, no cut-off
            x = 80 + (i % 3) * 220
            y = 380 + (i // 3) * 110
            # Move right slightly
            x = x + int(math.sin(t * 2 + i) * 10)
            draw_sperm_big(img, x, y, t, i, scale=1.1)
        draw_label(img, "300 MILLION!", 250)
    # SCENE 2: Tube - thick walls, sperms inside
    elif idx == 2:
        draw_tube_thick(img, t)
        for i in range(6):
            prog = (t - 14) / 10
            x = int(60 + prog * 600 + i * 15)
            x = 60 + ((x - 60) % 600)
            y = 480 + i * 85
            draw_sperm_big(img, x, y, t, i, scale=1.2)
        cv2.putText(img, "START ->", (20, 650), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        cv2.putText(img, "-> EGG", (W - 120, 650), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 100, 200), 2)
        draw_label(img, "THE RACE", 220)
    # SCENE 3: MOST DIE - RED X, grey dead sperms falling
    elif idx == 3:
        draw_tube_thick(img, t)
        # 2 alive
        for i in range(2):
            draw_sperm_big(img, 120 + i * 120, 500 + i * 150, t, i, scale=1.2)
        # 4 dead - RED X big, grey
        for i in range(4):
            x = 360 + (i % 2) * 140
            y = 480 + (i // 2) * 160
            cv2.putText(img, "X", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (255, 0, 0), 5)
            cv2.putText(img, "TIRED", (x - 10, y + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        draw_label(img, "MOST DIE!", 220, color=(255, 50, 50))
    # SCENE 4: Egg - good egg
    elif idx == 4:
        draw_egg_good(img, 360, 650, t)
        draw_label(img, "THE EGG", 300)
    # SCENE 5: Collision - NO cyan circle, yellow flash only
    elif idx == 5:
        draw_egg_good(img, 480, 650, t)
        prog = (t - 41) / 10
        sx = int(50 + prog * 280)
        sy = 650
        # Stop at egg wall
        if sx > 320:
            sx = 320
        draw_sperm_big(img, sx, sy, t, 0, scale=1.3)
        if prog > 0.85:
            # FIX: Small yellow flash on wall, not big cyan circle
            cv2.circle(img, (330, 650), 35, (255, 255, 0), -1)
            cv2.circle(img, (330, 650), 55, (255, 255, 255), 3)
            draw_label(img, "COLLISION!", 300, color=(255, 255, 0))
        else:
            draw_label(img, "ONE HITS IT!", 300)
    # SCENE 6: Locked - BIG lock on egg wall, RED X for others
    elif idx == 6:
        draw_egg_good(img, 360, 650, t)
        # FIX: Big lock on top of egg, not tiny inside
        cv2.circle(img, (360, 480), 55, (255, 220, 0), -1)
        cv2.rectangle(img, (325, 480), (395, 540), (255, 220, 0), -1)
        cv2.circle(img, (360, 500), 18, (80, 40, 70), -1)
        cv2.rectangle(img, (352, 500), (368, 525), (80, 40, 70), -1)
        # Other sperms - RED X big
        for i in range(3):
            x = 80 + i * 50
            y = 280 + i * 60
            cv2.putText(img, "X", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 0, 0), 4)
        draw_label(img, "LOCKED!", 300, color=(255, 255, 0))
        cv2.putText(img, "No one else can enter", (190, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    # SCENE 7: Division - FIX grammar, clean split
    elif idx == 7:
        draw_egg_good(img, 360, 650, t)
        stage = int((t - 60) / 3.5)
        if stage < 1:
            count = 1
            pos = [(0, 0)]
            label_txt = "1 CELL!"
        elif stage < 2:
            count = 2
            pos = [(-42, 0), (42, 0)]
            label_txt = "2 CELLS!"
        elif stage < 3:
            count = 4
            pos = [(-42, -42), (42, -42), (-42, 42), (42, 42)]
            label_txt = "4 CELLS!"
        else:
            count = 8
            pos = [(-55, -55), (0, -55), (55, -55), (-55, 0), (55, 0), (-55, 55), (0, 55), (55, 55)]
            label_txt = "8 CELLS!"
        for (ox, oy) in pos:
            r = 42 if count <= 2 else 30 if count == 4 else 22
            cv2.circle(img, (360 + ox, 650 + oy), r, (255, 240, 250), -1)
            cv2.circle(img, (360 + ox, 650 + oy), r, (220, 170, 200), 2)
            cv2.circle(img, (360 + ox, 650 + oy), r // 2, (255, 210, 230), -1)
        draw_label(img, label_txt, 300, color=(255, 255, 0))
    # SCENE 8: Baby - bigger, CTA only last 3s
    elif idx == 8:
        prog = (t - 74) / 16
        cx, cy = 360, 650
        cv2.circle(img, (cx, cy), 260, (200, 140, 170), -1)
        cv2.circle(img, (cx, cy), 240, (230, 170, 200), -1)
        if prog < 0.3:
            cv2.circle(img, (cx, cy), 35, (255, 200, 220), -1)
            cv2.circle(img, (cx, cy), 20, (180, 100, 150), -1)
            draw_label(img, "WEEK 4", 300)
            cv2.putText(img, "Tiny as a seed", (220, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        elif prog < 0.6:
            cv2.ellipse(img, (cx, cy), (55, 85), 0, 0, 360, (255, 210, 230), -1)
            cv2.circle(img, (cx, cy - 65), 38, (255, 220, 235), -1)
            cv2.circle(img, (cx - 12, cy - 70), 5, (50, 50, 50), -1)
            cv2.circle(img, (cx + 12, cy - 70), 5, (50, 50, 50), -1)
            draw_label(img, "WEEK 12", 300)
            cv2.putText(img, "Fingers + toes", (230, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        elif prog < 0.85:
            cv2.ellipse(img, (cx, cy), (85, 125), 20, 0, 360, (255, 210, 230), -1)
            cv2.circle(img, (cx - 20, cy - 95), 52, (255, 220, 235), -1)
            cv2.circle(img, (cx - 35, cy - 100), 6, (50, 50, 50), -1)
            cv2.circle(img, (cx - 5, cy - 100), 6, (50, 50, 50), -1)
            draw_label(img, "WEEK 24", 300)
            cv2.putText(img, "Can hear you", (240, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        else:
            # FIX: Full baby - head + body
            cv2.ellipse(img, (cx, cy + 60), (95, 110), 0, 0, 360, (255, 220, 210), -1)
            cv2.circle(img, (cx, cy - 70), 85, (255, 230, 220), -1)
            cv2.ellipse(img, (cx - 32, cy - 70), (16, 7), 0, 180, 360, (50, 50, 50), 3)
            cv2.ellipse(img, (cx + 32, cy - 70), (16, 7), 0, 180, 360, (50, 50, 50), 3)
            cv2.ellipse(img, (cx, cy - 30), (28, 16), 0, 0, 180, (200, 100, 120), 4)
            draw_label(img, "WEEK 40 - BABY!", 300, color=(255, 255, 0))
            cv2.putText(img, "From 1 cell to a baby!", (190, 1080), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        # FIX: CTA only last 3 seconds, not at 82s
        if progress > 0.96:
            cv2.putText(img, "FOLLOW FOR MORE!", (140, H - 280), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 0), 4)
    draw_timestamp(img, timestamp)
    draw_caption(img, caption)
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
    render_mp4("How does fertilization take place?", "fertilization_fixed_v2_90s.mp4", VIDEO_DURATION)
    print("FIXED V2 MP4 OK")
    print("SEO Title:", SEO_TITLE)
