import sys
import os
import cv2
import numpy as np

base = os.path.join(
    os.path.dirname(__file__),
    ".."
)
sys.path.insert(0, base)

from simulation.router import get_simulation_for_topic

W = 720
H = 1280
FPS = 30

def hex_to_bgr(hex_color):
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return (b, g, r)

def draw_frame(frame):
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img[:] = (15, 15, 25)
    # Draw shapes
    for s in frame.get('shapes', []):
        sid = s.get('id', '')
        x = int(s.get('x', 0.5) * W)
        y = int(s.get('y', 0.5) * H)
        color = (255, 255, 255)
        if 'color' in s:
            color = hex_to_bgr(s['color'])
        if sid == 'piston':
            cv2.rectangle(
                img,
                (x - 120, y - 40),
                (x + 120, y + 40),
                (180, 180, 180),
                -1
            )
        elif sid == 'cylinder':
            cv2.rectangle(
                img,
                (x - 150, y - 300),
                (x + 150, y + 300),
                (100, 100, 100),
                3
            )
        elif 'atrium' in sid or 'ventricle' in sid:
            scale = s.get('scale', 1.0)
            rad = int(120 * scale)
            cv2.ellipse(
                img,
                (x, y),
                (rad, rad),
                0, 0, 360,
                color,
                -1
            )
        elif sid == 'egg':
            cv2.circle(img, (x, y), 120, (180, 80, 200), -1)
        elif sid == 'zygote':
            count = s.get('count', 1)
            if count > 0:
                for i in range(min(count, 8)):
                    ox = (i % 4 - 1) * 40
                    oy = (i // 4 - 0) * 40
                    cv2.circle(
                        img,
                        (x + ox, y + oy),
                        35,
                        (255, 200, 220),
                        -1
                    )
        elif sid == 'spark':
            inten = s.get('intensity', 0)
            if inten > 0.1:
                cv2.circle(
                    img,
                    (x, y),
                    int(60 * inten + 10),
                    (0, 200, 255),
                    -1
                )
        elif sid == 'system':
            cv2.circle(img, (x, y), 200, (50, 50, 60), 2)
    # Draw particles
    for p in frame.get('particles', []):
        px = int(p.get('x', 0.5) * W)
        py = int(p.get('y', 0.5) * H)
        col = (0, 255, 100)
        if 'color' in p:
            col = hex_to_bgr(p['color'])
        cv2.circle(img, (px, py), 8, col, -1)
    # Draw labels
    for lab in frame.get('labels', []):
        txt = lab.get('text', '')
        lx = int(lab.get('x', 0.5) * W)
        ly = int(lab.get('y', 0.05) * H)
        cv2.putText(
            img,
            txt,
            (lx - 200, ly + 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )
    # Draw time
    t = frame.get('t', 0)
    cv2.putText(
        img,
        f"t={t:.1f}s",
        (30, H - 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (150, 150, 150),
        2
    )
    return img

def render_mp4(title, desc="", out="output.mp4", duration=10):
    topic = {'title': title, 'description': desc}
    sim = get_simulation_for_topic(topic)
    print("Using:", sim.__class__.__name__)
    writer = cv2.VideoWriter(
        out,
        cv2.VideoWriter_fourcc(*'mp4v'),
        FPS,
        (W, H)
    )
    total = int(duration * FPS)
    dt = 1.0 / FPS
    for i in range(total):
        frame = sim.update(dt)
        img = draw_frame(frame)
        writer.write(img)
        if i % 100 == 0:
            print(f"Frame {i}/{total}")
    writer.release()
    print("Saved:", out)
    return out

if __name__ == "__main__":
    render_mp4(
        "How does fertilization take place?",
        "",
        "fertilization.mp4",
        10
    )
    print("MP4 OK")
