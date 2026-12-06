import sys
import os
import cv2
import numpy as np
import math
import random

base = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, base)
from simulation.router import get_simulation_for_topic

W = 720
H = 1280
FPS = 30
VIDEO_DURATION = 90
TITLE = "How Fertilization Works"
SEO_TITLE = "How Fertilization Works | One Sperm Wins"

# ORIGINAL narration - our own words, not theirs
# Short phrases, one idea at a time
PHRASES = [
    (0, 7, "One egg is waiting."),
    (7, 14, "300 million sperm start the race."),
    (14, 24, "The tube is long. Most get lost."),
    (24, 33, "Only a few reach the egg."),
    (33, 43, "One breaks through."),
    (43, 52, "The egg locks. Game over for the rest."),
    (52, 66, "One cell becomes two. Then four. Then many."),
    (66, 76, "It travels to the uterus."),
    (76, 90, "And a new life has begun."),
]

def get_phrase(t):
    for s, e, txt in PHRASES:
        if s <= t < e:
            return txt
    return PHRASES[-1][2]

def warm_bg_original(img):
    # ORIGINAL warm palette - our own, inspired by biology, not their exact red
    for y in range(H):
        r = y / H
        b = int(55 + r * 25)
        g = int(35 + r * 30)
        rr = int(95 + r * 45)
        img[y, :] = (b, g, rr)
    # Soft grain for texture - our own method
    noise = np.random.randint(-6, 6, (H, W, 3), dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise * 0.25, 0, 255).astype(np.uint8)
    return img

def draw_egg_original(img, x, y, radius, t):
    # ORIGINAL egg - soft peach, textured, not their exact speckled black egg
    cv2.circle(img, (x, y), radius + 18, (255, 200, 170), -1)
    cv2.circle(img, (x, y), radius, (245, 190, 175), -1)
    # Soft texture dots - our own
    np.random.seed(42)
    for i in range(220):
        ang = random.random() * 2 * math.pi
        dist = random.random() * radius * 0.85
        gx = int(x + math.cos(ang) * dist)
        gy = int(y + math.sin(ang) * dist)
        shade = random.randint(190, 240)
        cv2.circle(img, (gx, gy), 2, (shade, shade - 25, shade - 30), -1)
    cv2.circle(img, (x, y), radius, (255, 230, 210), 4)
    cv2.circle(img, (x, y), radius // 2, (255, 225, 205), -1)
    cv2.circle(img, (x, y), radius // 3, (235, 175, 165), -1)
    cv2.ellipse(img, (x - radius // 2, y - radius // 2), (radius // 3, radius // 5), -30, 0, 360, (255, 245, 235), -1)

def draw_sperm_original(img, x, y, t, idx, scale=1.0):
    # ORIGINAL sperm - warm white, smooth tail, our own drawing
    pts = []
    for i in range(28):
        tx = int(x - i * 6 * scale)
        ty = int(y + math.sin(t * 9 + idx + i * 0.35) * (5 + i * 0.35) * scale)
        pts.append((tx, ty))
    pts = np.array(pts, dtype=np.int32)
    cv2.polylines(img, [pts], False, (240, 220, 210), int(4 * scale))
    cv2.polylines(img, [pts], False, (255, 245, 230), int(2 * scale))
    # Head - soft oval
    cv2.ellipse(img, (x + int(20 * scale), y), (int(22 * scale), int(13 * scale)), 0, 0, 360, (245, 225, 215), -1)
    cv2.ellipse(img, (x + int(26 * scale), y - int(3 * scale)), (int(10 * scale), int(6 * scale)), -20, 0, 360, (255, 250, 240), -1)

def draw_frame(t, progress):
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img = warm_bg_original(img)
    # Title - OUR title, top, small
    cv2.rectangle(img, (0, 0), (W, 60), (0, 0, 0), -1)
    (tw, th), _ = cv2.getTextSize(TITLE, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    cv2.putText(img, TITLE, ((W - tw) // 2, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    # MAIN VISUAL - Full screen, one clear scene, not copied split-screen
    if t < 7:
        # One egg waiting, centered, large
        draw_egg_original(img, 360, 600, 170, t)
        cv2.putText(img, "1 EGG", (300, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 0), 4)
    elif t < 14:
        # Many sperm, all swimming right, inside screen
        for i in range(16):
            x = 70 + (i % 4) * 180
            y = 350 + (i // 4) * 130
            draw_sperm_original(img, x, y, t, i, scale=1.0)
        cv2.putText(img, "300 MILLION", (220, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 0), 4)
    elif t < 24:
        # Tube - our own tunnel shape
        cv2.rectangle(img, (0, 380), (W, 820), (170, 90, 80), -1)
        cv2.rectangle(img, (0, 400), (W, 780), (200, 120, 105), -1)
        for i in range(6):
            prog = (t - 14) / 10
            x = int(60 + prog * 550)
            y = 480 + i * 65
            draw_sperm_original(img, x, y, t, i, scale=1.1)
        cv2.putText(img, "THE LONG TUBE", (200, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 0), 4)
    elif t < 33:
        # Most get lost - faded, falling
        for i in range(2):
            draw_sperm_original(img, 150 + i * 150, 500, t, i, scale=1.1)
        for i in range(4):
            x = 400 + (i % 2) * 120
            y = 480 + (i // 2) * 140
            cv2.putText(img, "X", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 60, 60), 4)
        cv2.putText(img, "MOST DON'T MAKE IT", (150, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 80, 80), 4)
    elif t < 43:
        # One breaks through
        draw_egg_original(img, 480, 600, 160, t)
        prog = (t - 33) / 10
        sx = int(50 + prog * 280)
        if sx > 330:
            sx = 330
        draw_sperm_original(img, sx, 600, t, 0, scale=1.3)
        if prog > 0.8:
            cv2.circle(img, (335, 600), 30, (255, 255, 0), -1)
        cv2.putText(img, "ONE BREAKS THROUGH", (130, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 0), 4)
    elif t < 52:
        # Locked
        draw_egg_original(img, 360, 600, 170, t)
        # Big lock icon - our own, on egg
        cv2.rectangle(img, (320, 560), (400, 620), (255, 220, 0), -1)
        cv2.circle(img, (360, 555), 28, (255, 220, 0), 5)
        cv2.circle(img, (360, 590), 12, (80, 40, 60), -1)
        for i in range(3):
            cv2.putText(img, "X", (80 + i * 50, 300 + i * 50), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 60, 60), 4)
        cv2.putText(img, "LOCKED!", (260, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 0), 4)
    elif t < 66:
        # Division - soft balls, our own
        draw_egg_original(img, 360, 600, 170, t)
        stage = int((t - 52) / 4.5)
        if stage < 1:
            cells = [(0, 0)]
            lab = "1 CELL"
        elif stage < 2:
            cells = [(-40, 0), (40, 0)]
            lab = "2 CELLS"
        else:
            cells = [(-40, -40), (40, -40), (-40, 40), (40, 40)]
            lab = "DIVIDING"
        for (ox, oy) in cells:
            r = 42 if len(cells) == 1 else 32
            cv2.circle(img, (360 + ox, 600 + oy), r, (255, 235, 220), -1)
            cv2.circle(img, (360 + ox, 600 + oy), r, (230, 180, 170), 2)
        cv2.putText(img, lab, (280, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 0), 4)
    elif t < 76:
        # Travel to uterus
        cx = int(100 + (t - 66) * 45)
        draw_egg_original(img, cx, 600, 90, t)
        cv2.ellipse(img, (550, 600), (140, 110), 0, 0, 360, (210, 130, 115), -1)
        cv2.putText(img, "TRAVELLING...", (200, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 0), 4)
    else:
        # New life - soft glow
        draw_egg_original(img, 360, 600, 170, t)
        cv2.circle(img, (360, 600), 60, (255, 255, 220), -1)
        cv2.putText(img, "NEW LIFE BEGUN", (180, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 0), 4)
    # Caption - OUR short phrase, bottom, one line
    phrase = get_phrase(t)
    (tw2, th2), _ = cv2.getTextSize(phrase, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    x2 = (W - tw2) // 2
    y2 = H - 180
    cv2.rectangle(img, (x2 - 14, y2 - th2 - 10), (x2 + tw2 + 14, y2 + 10), (0, 0, 0), -1)
    cv2.putText(img, phrase, (x2, y2), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    # Progress
    bar_y = H - 40
    cv2.rectangle(img, (0, bar_y), (W, H), (0, 0, 0), -1)
    fill = int(W * progress)
    cv2.rectangle(img, (0, bar_y), (fill, H), (255, 150, 100), -1)
    if progress > 0.96:
        cv2.putText(img, "FOLLOW FOR MORE", (200, H - 100), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 3)
    return img

def render_mp4(title, out="output.mp4", duration=VIDEO_DURATION):
    if duration < 60:
        duration = 60
    if duration > 180:
        duration = 180
    topic = {'title': title, 'description': ""}
    sim = get_simulation_for_topic(topic)
    print("Style: Original - inspired by technique, not copied")
    print("Title:", TITLE)
    writer = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))
    total = int(duration * FPS)
    for i in range(total):
        t = i / FPS
        progress = i / total
        img = draw_frame(t, progress)
        writer.write(img)
        if i % 500 == 0:
            print(f"Frame {i}/{total} - {int(t)}s - {get_phrase(t)}")
    writer.release()
    print("Saved:", out)
    return out

if __name__ == "__main__":
    render_mp4("How Fertilization Works", "fertilization_original_90s.mp4", VIDEO_DURATION)
    print("ORIGINAL MP4 OK")
    print("SEO Title:", SEO_TITLE)
