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

def make_beautiful_background(t):
    img = np.zeros((H, W, 3), dtype=np.uint8)
    # Deep cinematic gradient - dark blue to purple
    for y in range(H):
        ratio = y / H
        r = int(12 + ratio * 25)
        g = int(10 + ratio * 15)
        b = int(35 + ratio * 30)
        img[y, :] = (b, g, r)
    # Soft glowing orbs in background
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
    # Tiny floating dust - bokeh
    for i in range(30):
        bx = (i * 97 + int(t * 10)) % W
        by = (i * 149) % H
        cv2.circle(img, (bx, by), 3, (120, 100, 140), -1)
    # Vignette - darker edges, focus in center
    for y in range(H):
        for x in range(0, W, 40):
            dx = (x - W / 2) / (W / 2)
            dy = (y - H / 2) / (H / 2)
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > 1.0:
                img[y, x:x + 40] = img[y, x:x + 40] * 0.6
    return img

def draw_beautiful_ovum(img, x, y, t):
    # Outer glow - soft halo
    overlay = img.copy()
    cv2.circle(overlay, (x, y), 210, (180, 120, 200), -1)
    cv2.addWeighted(overlay, 0.35, img, 0.65, 0, img)
    # Zona pellucida - thick translucent ring
    cv2.circle(img, (x, y), 175, (220, 190, 230), -1)
    cv2.circle(img, (x, y), 168, (200, 170, 210), 3)
    # Inner cell - warm pink, glossy
    cv2.circle(img, (x, y), 145, (235, 160, 195), -1)
    # Soft gradient inside - lighter top left
    overlay2 = img.copy()
    cv2.circle(overlay2, (x - 40, y - 40), 90, (255, 210, 230), -1)
    cv2.addWeighted(overlay2, 0.4, img, 0.6, 0, img)
    # Grainy cytoplasm - beautiful texture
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
    # Nucleus - glowing center
    cv2.circle(img, (x, y), 42, (255, 230, 240), -1)
    cv2.circle(img, (x, y), 28, (220, 150, 190), -1)
    cv2.circle(img, (x, y), 12, (255, 255, 255), -1)
    # Big glossy highlight - like real cell photo
    cv2.ellipse(
        img, (x - 55, y - 70), (45, 25),
        -30, 0, 360, (255, 240, 250), -1
    )
    # Pulse ring - breathing effect
    pulse = int(5 * math.sin(t * 2) + 180)
    cv2.circle(img, (x, y), pulse, (255, 220, 240), 2)

def draw_beautiful_sperm(img, x, y, t, idx):
    # Glow behind sperm
    overlay = img.copy()
    cv2.circle(overlay, (x, y), 35, (100, 180, 255), -1)
    cv2.addWeighted(overlay, 0.2, img, 0.8, 0, img)
    # Tail - elegant wavy flagellum, longer and smoother
    pts = []
    phase = t * 12 + idx * 0.8
    for i in range(30):
        tx = x - i * 5
        ty = y + int(math.sin(phase + i * 0.35) * (3 + i * 0.5))
        pts.append((tx, ty))
    pts = np.array(pts, dtype=np.int32)
    # Tail glow
    cv2.polylines(img, [pts], False, (150, 200, 255), 5)
    cv2.polylines(img, [pts], False, (255, 255, 255), 2)
    # Midpiece - golden neck
    cv2.ellipse(
        img, (x + 6, y), (14, 6),
        0, 0, 360, (255, 200, 100), -1
    )
    # Head - beautiful oval, white with blue shine
    cv2.ellipse(
        img, (x + 22, y), (18, 10),
        0, 0, 360, (255, 255, 255), -1
    )
    # Head shine
    cv2.ellipse(
        img, (x + 26, y - 2), (7, 4),
        0, 0, 360, (200, 230, 255), -1
    )
    # Acrosome cap - soft blue tip
    cv2.ellipse(
        img, (x + 32, y), (6, 8),
        0, 0, 360, (170, 210, 255), -1
    )

def draw_beautiful_label(img, text, x, y, is_title=False):
    # Pill background for label
    if is_title:
        font_scale = 1.1
        thick = 3
        pad_x = 30
        pad_y = 20
        bg_col = (60, 30, 70)
    else:
        font_scale = 0.75
        thick = 2
        pad_x = 22
        pad_y = 14
        bg_col = (40, 25, 50)
    (tw, th), _ = cv2.getTextSize(
        text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thick
    )
    x1 = x - pad_x
    y1 = y - th - pad_y
    x2 = x + tw + pad_x
    y2 = y + pad_y
    # Rounded pill - draw as rectangle with soft edge
    overlay = img.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), bg_col, -1)
    cv2.addWeighted(overlay, 0.85, img, 0.15, 0, img)
    cv2.rectangle(img, (x1, y1), (x2, y2), (200, 170, 210), 2)
    cv2.putText(
        img, text, (x, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        font_scale, (255, 255, 255), thick
    )

def draw_progress_bar(img, progress):
    # Beautiful progress bar at bottom
    bar_y = H - 90
    bar_x1 = 40
    bar_x2 = W - 40
    bar_w = bar_x2 - bar_x1
    # Background track
    cv2.rectangle(
        img, (bar_x1, bar_y), (bar_x2, bar_y + 10),
        (60, 50, 70), -1
    )
    # Filled part - gradient pink to purple
    fill_w = int(bar_w * progress)
    if fill_w > 0:
        cv2.rectangle(
            img, (bar_x1, bar_y),
            (bar_x1 + fill_w, bar_y + 10),
            (180, 120, 220), -1
        )
    # Glow dot at end
    dot_x = bar_x1 + fill_w
    cv2.circle(img, (dot_x, bar_y + 5), 10, (255, 220, 240), -1)

def draw_frame(frame, t, progress):
    img = make_beautiful_background(t)
    # Draw ovum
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
                # Dividing cells - beautiful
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
    # Draw beautiful sperms
    for idx, p in enumerate(frame.get('particles', [])):
        px = int(p.get('x', 0.5) * W)
        py = int(p.get('y', 0.5) * H)
        draw_beautiful_sperm(img, px, py, t, idx)
    # Title at top - beautiful
    if progress < 0.15:
        draw_beautiful_label(
            img, "FERTILIZATION", 60, 90, True
        )
    # Labels from simulation
    for lab in frame.get('labels', []):
        txt = lab.get('text', '')
        lx = int(lab.get('x', 0.5) * W)
        ly = int(lab.get('y', 0.05) * H)
        draw_beautiful_label(img, txt, lx - 180, ly + 80, False)
    # Progress bar
    draw_progress_bar(img, progress)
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
        progress = i / total
        img = draw_frame(frame, frame.get('t', 0), progress)
        writer.write(img)
        if i % 100 == 0:
            print(f"Frame {i}/{total}")
    writer.release()
    print("Saved:", out)
    return out

if __name__ == "__main__":
    render_mp4(
        "How does fertilization take place?",
        "fertilization_beautiful.mp4",
        10
    )
    print("BEAUTIFUL MP4 OK")
