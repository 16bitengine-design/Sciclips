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

# VIRAL CONFIG - 60 to 180 seconds rule
VIDEO_DURATION = 90
SEO_TITLE = "One Sperm Wins Against 300 Million | How Life Begins"
HOOK_TEXT = "300 MILLION SPERM..."
HOOK_TEXT_2 = "ONLY ONE WINS!"

# Full 90s story arc - captions keep retention for 60-180s
CAPTIONS = [
    (0.0, 5.0, "300 MILLION sperm race..."),
    (5.0, 10.0, "Only ONE will make it..."),
    (10.0, 16.0, "This is the greatest race in nature."),
    (16.0, 23.0, "Each sperm swims 15 cm..."),
    (23.0, 30.0, "That is like YOU swimming 10 km!"),
    (30.0, 38.0, "Most will die on the way..."),
    (38.0, 45.0, "Only the strongest survive..."),
    (45.0, 53.0, "Look! The egg is waiting..."),
    (53.0, 60.0, "One sperm breaks through!"),
    (60.0, 68.0, "The door LOCKS instantly!"),
    (68.0, 76.0, "No other sperm can enter now."),
    (76.0, 84.0, "Two cells become ONE new life..."),
    (84.0, 90.0, "Follow for Part 2 - How YOU grew!"),
]

def hex_to_bgr(h):
    h = h.lstrip("#")
    r = int(h[0:2], 16)
    g = int(h[2:4], 16)
    b = int(h[4:6], 16)
    return (b, g, r)

def make_beautiful_background(t):
    img = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        ratio = y / H
        r = int(12 + ratio * 25)
        g = int(10 + ratio * 15)
        b = int(35 + ratio * 30)
        img[y, :] = (b, g, r)
    for i in range(8):
        cx = (i * 173 + 100) % W
        cy = (i * 271 + 150) % H
        radius = 90 + int(math.sin(t + i) * 20)
        overlay = img.copy()
        cv2.circle(
            overlay,
            (cx, cy),
            radius,
            (80, 40, 90),
            -1
        )
        cv2.addWeighted(overlay, 0.25, img, 0.75, 0, img)
    for i in range(30):
        bx = (i * 97 + int(t * 10)) % W
        by = (i * 149) % H
        cv2.circle(img, (bx, by), 3, (120, 100, 140), -1)
    for y in range(H):
        for x in range(0, W, 40):
            dx = (x - W / 2) / (W / 2)
            dy = (y - H / 2) / (H / 2)
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > 1.0:
                img[y, x:x + 40] = img[y, x:x + 40] * 0.6
    return img

def draw_beautiful_ovum(img, x, y, t):
    overlay = img.copy()
    cv2.circle(overlay, (x, y), 210, (180, 120, 200), -1)
    cv2.addWeighted(overlay, 0.35, img, 0.65, 0, img)
    cv2.circle(img, (x, y), 175, (220, 190, 230), -1)
    cv2.circle(img, (x, y), 168, (200, 170, 210), 3)
    cv2.circle(img, (x, y), 145, (235, 160, 195), -1)
    overlay2 = img.copy()
    cv2.circle(overlay2, (x - 40, y - 40), 90, (255, 210, 230), -1)
    cv2.addWeighted(overlay2, 0.4, img, 0.6, 0, img)
    np.random.seed(42)
    for i in range(120):
        gx = x + int(np.random.randint(-110, 110))
        gy = y + int(np.random.randint(-110, 110))
        if (gx - x) ** 2 + (gy - y) ** 2 < 12000:
            shade = np.random.randint(0, 3)
            if shade == 0:
                col = (230, 180, 210)
            elif shade == 1:
                col = (250, 200, 225)
            else:
                col = (210, 140, 175)
            cv2.circle(img, (gx, gy), 5, col, -1)
    cv2.circle(img, (x, y), 42, (255, 230, 240), -1)
    cv2.circle(img, (x, y), 28, (220, 150, 190), -1)
    cv2.circle(img, (x, y), 12, (255, 255, 255), -1)
    cv2.ellipse(
        img, (x - 55, y - 70), (45, 25),
        -30, 0, 360, (255, 240, 250), -1
    )
    pulse = int(5 * math.sin(t * 2) + 180)
    cv2.circle(img, (x, y), pulse, (255, 220, 240), 2)

def draw_beautiful_sperm(img, x, y, t, idx):
    overlay = img.copy()
    cv2.circle(overlay, (x, y), 35, (100, 180, 255), -1)
    cv2.addWeighted(overlay, 0.2, img, 0.8, 0, img)
    pts = []
    phase = t * 12 + idx * 0.8
    for i in range(30):
        tx = x - i * 5
        ty = y + int(math.sin(phase + i * 0.35) * (3 + i * 0.5))
        pts.append((tx, ty))
    pts = np.array(pts, dtype=np.int32)
    cv2.polylines(img, [pts], False, (150, 200, 255), 5)
    cv2.polylines(img, [pts], False, (255, 255, 255), 2)
    cv2.ellipse(
        img, (x + 6, y), (14, 6),
        0, 0, 360, (255, 200, 100), -1
    )
    cv2.ellipse(
        img, (x + 22, y), (18, 10),
        0, 0, 360, (255, 255, 255), -1
    )
    cv2.ellipse(
        img, (x + 26, y - 2), (7, 4),
        0, 0, 360, (200, 230, 255), -1
    )
    cv2.ellipse(
        img, (x + 32, y), (6, 8),
        0, 0, 360, (170, 210, 255), -1
    )

def draw_center_text(img, text, y, scale, color):
    (tw, th), _ = cv2.getTextSize(
        text, cv2.FONT_HERSHEY_SIMPLEX, scale, 4
    )
    x = (W - tw) // 2
    cv2.putText(
        img, text, (x + 4, y + 4),
        cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 6
    )
    cv2.putText(
        img, text, (x, y),
        cv2.FONT_HERSHEY_SIMPLEX, scale, color, 4
    )
    return y + th + 20

def draw_caption(img, text):
    (tw, th), _ = cv2.getTextSize(
        text, cv2.FONT_HERSHEY_SIMPLEX, 0.85, 3
    )
    x = (W - tw) // 2
    y = H - 180
    cv2.rectangle(
        img,
        (x - 20, y - th - 15),
        (x + tw + 20, y + 15),
        (0, 0, 0),
        -1
    )
    cv2.putText(
        img, text, (x, y),
        cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 255), 3
    )

def draw_progress_bar(img, progress):
    bar_y = H - 90
    bar_x1 = 40
    bar_x2 = W - 40
    bar_w = bar_x2 - bar_x1
    cv2.rectangle(
        img, (bar_x1, bar_y), (bar_x2, bar_y + 10),
        (60, 50, 70), -1
    )
    fill_w = int(bar_w * progress)
    if fill_w > 0:
        cv2.rectangle(
            img, (bar_x1, bar_y),
            (bar_x1 + fill_w, bar_y + 10),
            (180, 120, 220), -1
        )
    dot_x = bar_x1 + fill_w
    cv2.circle(img, (dot_x, bar_y + 5), 10, (255, 220, 240), -1)
    # Time remaining - helps 60-180s retention
    mins = int((1 - progress) * VIDEO_DURATION // 60)
    secs = int((1 - progress) * VIDEO_DURATION % 60)
    time_txt = f"{mins}:{secs:02d} left"
    cv2.putText(
        img, time_txt, (bar_x1, bar_y - 15),
        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 2
    )

def get_caption_for_time(t):
    for start, end, text in CAPTIONS:
        if start <= t < end:
            return text
    return ""

def draw_frame(frame, t, progress):
    img = make_beautiful_background(t)
    # HOOK - First 5 seconds for 90s video
    if t < 5.0:
        overlay = img.copy()
        cv2.rectangle(overlay, (0, 0), (W, H), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.3, img, 0.7, 0, img)
        draw_center_text(img, HOOK_TEXT, 500, 1.2, (255, 255, 0))
        draw_center_text(img, HOOK_TEXT_2, 580, 1.2, (255, 100, 200))
        draw_center_text(img, "Watch till the end...", 650, 0.7, (255, 255, 255))
    else:
        for s in frame.get('shapes', []):
            sid = s.get('id', '')
            x = int(s.get('x', 0.5) * W)
            y = int(s.get('y', 0.5) * H)
            if sid == 'egg':
                draw_beautiful_ovum(img, x, y, t)
            if sid == 'zygote':
                count = s.get('count', 1)
                if count > 0 and count < 10:
                    draw_beautiful_ovum(img, x, y, t)
                    for i in range(min(count, 8)):
                        ox = (i % 2 - 0.5) * 70
                        oy = (i // 2 - 0.5) * 70
                        cv2.circle(
                            img,
                            (int(x + ox), int(y + oy)),
                            34,
                            (255, 220, 235),
                            -1
                        )
                        cv2.circle(
                            img,
                            (int(x + ox), int(y + oy)),
                            34,
                            (220, 170, 200),
                            2
                        )
        for idx, p in enumerate(frame.get('particles', [])):
            px = int(p.get('x', 0.5) * W)
            py = int(p.get('y', 0.5) * H)
            draw_beautiful_sperm(img, px, py, t, idx)
        cap = get_caption_for_time(t)
        if cap != "":
            draw_caption(img, cap)
        cv2.putText(
            img, "HOW LIFE BEGINS",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
        )
        if progress > 0.92:
            draw_center_text(img, "FOLLOW FOR MORE!", H - 280, 1.0, (255, 255, 0))
            draw_center_text(img, "Part 2 Tomorrow", H - 230, 0.7, (255, 255, 255))
    draw_progress_bar(img, progress)
    return img

def render_mp4(title, out="output.mp4", duration=VIDEO_DURATION):
    # Enforce 60-180s rule
    if duration < 60:
        print("Duration too short, fixing to 60s")
        duration = 60
    if duration > 180:
        print("Duration too long, fixing to 180s")
        duration = 180
    topic = {'title': title, 'description': ""}
    sim = get_simulation_for_topic(topic)
    print("SEO Title:", SEO_TITLE)
    print("Duration:", duration, "seconds")
    print("Frames:", duration * FPS)
    print("Using:", sim.__class__.__name__)
    writer = cv2.VideoWriter(
        out,
        cv2.VideoWriter_fourcc(*'mp4v'),
        FPS, (W, H)
    )
    total = int(duration * FPS)
    dt = 1.0 / FPS
    for i in range(total):
        frame = sim.update(dt)
        progress = i / total
        img = draw_frame(frame, frame.get('t', 0), progress)
        writer.write(img)
        if i % 500 == 0:
            print(f"Frame {i}/{total} - {i // FPS}s")
    writer.release()
    print("Saved:", out)
    return out

if __name__ == "__main__":
    render_mp4(
        "How does fertilization take place?",
        "fertilization_90s.mp4",
        VIDEO_DURATION
    )
    print("90S VIRAL MP4 OK")
    print("SEO Title:", SEO_TITLE)
