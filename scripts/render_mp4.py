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
TITLE = "Pregnancy Process Day 1 to 14"
SEO_TITLE = "Pregnancy Process Day 1 to 14 | How Life Begins"

# Word-by-word narration - like viral video, one word at a time
WORDS = [
    (0, "Pregnancy"), (1, "starts"), (2, "from"), (3, "the"), (4, "first"),
    (5, "day"), (6, "of"), (7, "a"), (8, "woman's"), (9, "last"),
    (10, "menstrual"), (11, "period."), (13, "During"), (14, "the"),
    (15, "first"), (16, "14"), (17, "days,"), (18, "the"), (19, "body"),
    (20, "is"), (21, "preparing"), (22, "for"), (23, "pregnancy."),
    (25, "In"), (26, "the"), (27, "first"), (28, "few"), (29, "days,"),
    (30, "the"), (31, "uterus"), (32, "sheds"), (33, "its"), (34, "old"),
    (35, "lining."), (37, "After"), (38, "the"), (39, "period"), (40, "ends,"),
    (41, "the"), (42, "body"), (43, "makes"), (44, "hormones"), (45, "that"),
    (46, "help"), (47, "a"), (48, "new"), (49, "egg"), (50, "grow."),
    (52, "Around"), (53, "day"), (54, "14,"), (55, "ovulation"), (56, "happens."),
    (58, "One"), (59, "egg"), (60, "is"), (61, "released."), (63, "The"),
    (64, "egg"), (65, "moves"), (66, "into"), (67, "the"), (68, "fallopian"),
    (69, "tube."), (71, "If"), (72, "a"), (73, "sperm"), (74, "meets"), (75, "the"),
    (76, "egg,"), (77, "fertilization"), (78, "can"), (79, "happen."), (81, "The"),
    (82, "egg"), (83, "becomes"), (84, "a"), (85, "zygote."), (87, "It"),
    (88, "divides"), (89, "and"), (90, "moves"), (91, "to"), (92, "the"),
    (93, "uterus."),
]

def get_word(t):
    # One word at a time, 1 second per word
    for start, w in WORDS:
        if start <= t < start + 1.0:
            return w
    return ""

def warm_bg(img):
    # Warm flesh background - red/orange like viral video, not purple
    for y in range(H):
        r = y / H
        b = int(40 + r * 30)
        g = int(30 + r * 40)
        rr = int(120 + r * 60)
        img[y, :] = (b, g, rr)
    # Add grain / texture
    noise = np.random.randint(-8, 8, (H, W, 3), dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise * 0.3, 0, 255).astype(np.uint8)
    return img

def draw_realistic_egg(img, x, y, radius, t):
    # Realistic egg - speckled, glowing rim, like viral video
    # Outer glow
    overlay = img.copy()
    cv2.circle(overlay, (x, y), radius + 25, (255, 200, 180), -1)
    cv2.addWeighted(overlay, 0.35, img, 0.65, 0, img)
    # Main egg - dark speckled
    cv2.circle(img, (x, y), radius, (90, 80, 85), -1)
    # Speckles
    np.random.seed(123)
    for i in range(400):
        ang = random.random() * 2 * math.pi
        dist = random.random() * radius * 0.9
        gx = int(x + math.cos(ang) * dist)
        gy = int(y + math.sin(ang) * dist)
        shade = random.randint(60, 130)
        cv2.circle(img, (gx, gy), 2, (shade, shade - 10, shade - 15), -1)
    # Glowing rim
    cv2.circle(img, (x, y), radius, (255, 230, 210), 6)
    cv2.circle(img, (x, y), radius - 6, (255, 200, 180), 2)
    # Highlight
    cv2.ellipse(img, (x - radius // 2, y - radius // 2), (radius // 3, radius // 5), -30, 0, 360, (255, 240, 230), -1)

def draw_realistic_sperm(img, x, y, t, idx):
    # Silver shiny sperm, 3D like viral video
    # Tail - thick, wavy, grey-white
    pts = []
    for i in range(30):
        tx = int(x - i * 6)
        ty = int(y + math.sin(t * 8 + idx + i * 0.3) * (5 + i * 0.4))
        pts.append((tx, ty))
    pts = np.array(pts, dtype=np.int32)
    cv2.polylines(img, [pts], False, (180, 180, 185), 5)
    cv2.polylines(img, [pts], False, (230, 230, 235), 2)
    # Head - silver oval with highlight
    cv2.ellipse(img, (x + 18, y), (24, 14), 0, 0, 360, (160, 160, 170), -1)
    cv2.ellipse(img, (x + 22, y), (20, 11), 0, 0, 360, (200, 200, 210), -1)
    cv2.ellipse(img, (x + 28, y - 4), (8, 5), -20, 0, 360, (255, 255, 255), -1)
    cv2.circle(img, (x + 10, y - 2), 2, (40, 40, 40), -1)

def draw_bottom_loop(img, t):
    # Bottom 35% - ALWAYS sperm touching egg, loop never stops
    # Like viral video bottom panel
    y0 = int(H * 0.65)
    # Dark red background for bottom
    cv2.rectangle(img, (0, y0), (W, H), (60, 20, 40), -1)
    # Egg on right in bottom panel
    egg_x = 480
    egg_y = y0 + 140
    draw_realistic_egg(img, egg_x, egg_y, 110, t)
    # Sperm touching egg, wiggling
    sperm_x = 360 + int(math.sin(t * 3) * 8)
    sperm_y = egg_y
    draw_realistic_sperm(img, sperm_x, sperm_y, t, 0)
    # Glow where they touch
    cv2.circle(img, (400, egg_y), 25, (255, 220, 180), -1)
    cv2.circle(img, (400, egg_y), 15, (255, 255, 255), -1)

def draw_top_scene(img, t):
    # Top 65% - Story changes by timeline
    y0 = 0
    y1 = int(H * 0.65)
    # Clip to top area by drawing only there
    if t < 25:
        # Day 1-5: Uterus shedding / ovary
        # Big ovary shape
        cx, cy = 360, 380
        cv2.ellipse(img, (cx, cy), (220, 160), 0, 0, 360, (180, 90, 80), -1)
        cv2.ellipse(img, (cx, cy), (200, 140), 0, 0, 360, (200, 110, 95), -1)
        # Egg growing inside
        prog = t / 25
        r = int(20 + prog * 50)
        cv2.circle(img, (cx, cy), r, (255, 180, 150), -1)
        cv2.circle(img, (cx, cy), r // 2, (255, 220, 200), -1)
        cv2.putText(img, "DAY 1-5", (260, 620), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 3)
        cv2.putText(img, "Body preparing...", (220, 660), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 220, 200), 2)
    elif t < 52:
        # Day 10-14: Egg in ovary, follicle
        cx, cy = 360, 380
        cv2.circle(img, (cx, cy), 180, (255, 190, 160), -1)
        cv2.circle(img, (cx, cy), 160, (255, 210, 185), -1)
        # Bumpy follicle texture
        for i in range(30):
            ang = i * 0.21
            gx = int(cx + math.cos(ang) * 150)
            gy = int(cy + math.sin(ang) * 150)
            cv2.circle(img, (gx, gy), 18, (255, 170, 140), -1)
        cv2.circle(img, (cx, cy), 70, (255, 150, 120), -1)
        cv2.putText(img, "DAY 10-14", (260, 620), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 3)
        cv2.putText(img, "Egg growing in ovary", (200, 660), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 220, 200), 2)
    elif t < 68:
        # Day 14: Ovulation - egg released, moving to tube
        cx = int(200 + (t - 52) * 10)
        cy = 380
        draw_realistic_egg(img, cx, cy, 90, t)
        # Tube - red tunnel
        cv2.rectangle(img, (0, 500), (W, 580), (160, 80, 70), -1)
        cv2.putText(img, "DAY 14 - OVULATION", (180, 620), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 3)
        cv2.putText(img, "Egg released!", (250, 660), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 220, 200), 2)
    elif t < 82:
        # Fertilization - sperm swarm
        for i in range(12):
            x = 80 + (i % 4) * 160
            y = 250 + (i // 4) * 120
            draw_realistic_sperm(img, x, y, t, i)
        cv2.putText(img, "DAY 14 - SPERM ARRIVE", (160, 620), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 3)
    else:
        # Division - zygote dividing, orange balls like viral video
        cx, cy = 360, 380
        cv2.circle(img, (cx, cy), 170, (200, 180, 190), -1)
        cv2.circle(img, (cx, cy), 150, (230, 200, 210), -1)
        # Orange cell cluster
        for i in range(12):
            ang = i * 0.52
            gx = int(cx + math.cos(ang) * 70)
            gy = int(cy + math.sin(ang) * 70)
            cv2.circle(img, (gx, gy), 32, (255, 170, 120), -1)
            cv2.circle(img, (gx, gy), 25, (255, 190, 150), -1)
        cv2.putText(img, "ZYGOTE DIVIDING", (200, 620), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 3)
        cv2.putText(img, "Moving to uterus...", (210, 660), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 220, 200), 2)

def draw_frame(t, progress):
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img = warm_bg(img)
    # Title - ALWAYS on top like viral video
    cv2.rectangle(img, (0, 0), (W, 70), (0, 0, 0), -1)
    (tw, th), _ = cv2.getTextSize(TITLE, cv2.FONT_HERSHEY_SIMPLEX, 0.75, 2)
    x = (W - tw) // 2
    cv2.putText(img, TITLE, (x, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
    # Top scene
    draw_top_scene(img, t)
    # Divider line
    cv2.line(img, (0, int(H * 0.65)), (W, int(H * 0.65)), (255, 255, 255), 3)
    # Bottom loop - always sperm + egg
    draw_bottom_loop(img, t)
    # Word-by-word caption - ONE word, big, center, like viral video
    word = get_word(t)
    if word != "":
        (tw2, th2), _ = cv2.getTextSize(word.upper(), cv2.FONT_HERSHEY_SIMPLEX, 1.2, 4)
        x2 = (W - tw2) // 2
        y2 = int(H * 0.65) - 50
        cv2.putText(img, word.upper(), (x2 + 4, y2 + 4), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 6)
        cv2.putText(img, word.upper(), (x2, y2), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 4)
    # Progress bar
    bar_y = H - 20
    cv2.rectangle(img, (0, bar_y), (W, H), (0, 0, 0), -1)
    fill = int(W * progress)
    cv2.rectangle(img, (0, bar_y), (fill, H), (255, 100, 80), -1)
    # CTA only last 3s
    if progress > 0.96:
        cv2.putText(img, "FOLLOW FOR DAY 15-28", (140, H - 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 3)
    return img

def render_mp4(title, out="output.mp4", duration=VIDEO_DURATION):
    if duration < 60:
        duration = 60
    if duration > 180:
        duration = 180
    topic = {'title': title, 'description': ""}
    sim = get_simulation_for_topic(topic)
    print("Style: Viral Split-Screen - like @viral.calls5")
    print("Duration:", duration, "seconds")
    writer = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))
    total = int(duration * FPS)
    for i in range(total):
        t = i / FPS
        progress = i / total
        img = draw_frame(t, progress)
        writer.write(img)
        if i % 500 == 0:
            print(f"Frame {i}/{total} - {int(t)}s - word: {get_word(t)}")
    writer.release()
    print("Saved:", out)
    return out

if __name__ == "__main__":
    render_mp4("Pregnancy Process Day 1 to 14", "pregnancy_day1_14_90s.mp4", VIDEO_DURATION)
    print("VIRAL STYLE MP4 OK")
    print("SEO Title:", SEO_TITLE)
