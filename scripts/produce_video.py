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

def hex_to_bgr(h):
    h = h.lstrip("#")
    r = int(h[0:2], 16)
    g = int(h[2:4], 16)
    b = int(h[4:6], 16)
    return (b, g, r)

def draw_real_ovum(img, x, y, t):
    # Outer glow - zona pellucida
    cv2.circle(img, (x, y), 165, (180, 150, 200), -1)
    cv2.circle(img, (x, y), 155, (210, 180, 210), -1)
    # Main cell body - grainy pink
    cv2.circle(img, (x, y), 130, (200, 130, 170), -1)
    # Grain texture inside - like real cytoplasm
    for i in range(80):
        gx = x + int(np.random.randint(-100, 100))
        gy = y + int(np.random.randint(-100, 100))
        if (gx - x) ** 2 + (gy - y) ** 2 < 10000:
            cv2.circle(
                img, (gx, gy), 4,
                (220, 160, 190), -1
            )
    # Nucleus in middle
    cv2.circle(img, (x, y), 35, (240, 200, 220), -1)
    cv2.circle(img, (x, y), 20, (180, 100, 150), -1)
    # Shiny highlight
    cv2.circle(img, (x - 50, y - 60), 18, (255, 230, 240), -1)

def draw_real_sperm(img, x, y, t, angle=0):
    # Tail - long wavy flagellum
    pts = []
    for i in range(20):
        tx = x - i * 6
        ty = y + int(math.sin(t * 15 + i * 0.6) * 8)
        pts.append((tx, ty))
    pts = np.array(pts, dtype=np.int32)
    cv2.polylines(img, [pts], False, (240, 240, 255), 3)
    # Midpiece - thicker neck
    cv2.ellipse(img, (x + 5, y), (12, 5), 0, 0, 360, (200, 200, 255), -1)
    # Head - oval, real sperm head shape
    cv2.ellipse(img, (x + 18, y), (16, 9), 0, 0, 360, (255, 255, 255), -1)
    # Acrosome cap on head
    cv2.ellipse(img, (x + 24, y), (8, 7), 0, 0, 360, (220, 230, 255), -1)

def draw_frame(frame, t):
    img = np.zeros((H, W, 3), dtype=np.uint8)
    # Microscope background - dark fluid
    img[:] = (30, 25, 35)
    # Fluid bubbles in background
    for i in range(15):
        bx = (i * 137) % W
        by = (i * 211) % H
        cv2.circle(img, (bx, by), 20, (45, 40, 50), -1)
    # Draw ovum if present
    for s in frame.get('shapes', []):
        sid = s.get('id', '')
        x = int(s.get('x', 0.5) * W)
        y = int(s.get('y', 0.5) * H)
        if sid == 'egg':
            draw_real_ovum(img, x, y, t)
        if sid == 'zygote':
            count = s.get('count', 1)
            if count > 0 and count < 10:
                # After fertilization, egg divides
                # Draw dividing cells inside ovum
                draw_real_ovum(img, x, y, t)
                for i in range(min(count, 8)):
                    ox = (i % 2 - 0.5) * 60
                    oy = (i // 2 - 0.5) * 60
                    cv2.circle(
                        img,
                        (int(x + ox), int(y + oy)),
                        30,
                        (240, 200, 220),
                        -1
                    )
    # Draw real sperms
    for p in frame.get('particles', []):
        px = int(p.get('x', 0.5) * W)
        py = int(p.get('y', 0.5) * H)
        draw_real_sperm(img, px, py, t)
    # Labels
    for lab in frame.get('labels', []):
        txt = lab.get('text', '')
        lx = int(lab.get('x', 0.5) * W)
        ly = int(lab.get('y', 0.05) * H)
        cv2.putText(
            img, txt, (lx - 220, ly + 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75, (255, 255, 255), 2
        )
    return img

def render_mp4(title, out="output.mp4", duration=10):
    topic = {'title': title, 'description': ""}
    sim = get_simulation_for_topic(topic)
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
        img = draw_frame(frame, frame.get('t', 0))
        writer.write(img)
        if i % 100 == 0:
            print(f"Frame {i}/{total}")
    writer.release()
    print("Saved:", out)
    return out

if __name__ == "__main__":
    render_mp4(
        "How does fertilization take place?",
        "fertilization_real.mp4",
        10
    )
    print("REAL MP4 OK")
