import numpy as np
import cv2
import os
import math
import random

OUT = "assets"
os.makedirs(OUT, exist_ok=True)
W, H = 720, 1280

def grain(img, strength=6):
    noise = np.random.randint(-strength, strength, img.shape, dtype=np.int16)
    return np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)

def make_egg():
    # Realistic oocyte: zona pellucida, granular cytoplasm, nucleus
    S = 700
    img = np.zeros((S, S, 4), dtype=np.uint8)
    cx, cy = 350, 350
    # Zona pellucida - translucent outer ring
    cv2.circle(img, (cx, cy), 330, (200, 190, 210, 255), -1)
    cv2.circle(img, (cx, cy), 325, (220, 210, 225, 255), -1)
    # Cytoplasm - warm pink-beige with radial gradient
    for r in range(300, 0, -1):
        t = r / 300
        b = int(190 + (1-t)*30)
        g = int(165 + (1-t)*25)
        rr = int(185 + (1-t)*25)
        cv2.circle(img, (cx, cy), r, (b, g, rr, 255), -1)
    # Granules - many small dots for real cell texture
    np.random.seed(42)
    for _ in range(900):
        ang = np.random.uniform(0, 2*math.pi)
        dist = np.random.uniform(0, 280)
        gx = int(cx + math.cos(ang)*dist)
        gy = int(cy + math.sin(ang)*dist)
        shade = np.random.randint(150, 220)
        cv2.circle(img, (gx, gy), np.random.randint(1, 4), (shade, shade-15, shade-5, 180), -1)
    # Nucleus - large, soft
    cv2.circle(img, (cx, cy), 110, (210, 190, 200, 255), -1)
    cv2.circle(img, (cx, cy), 95, (225, 205, 215, 255), -1)
    cv2.circle(img, (cx, cy), 35, (200, 180, 195, 255), -1)
    # Nucleolus
    cv2.circle(img, (cx-20, cy-15), 18, (190, 170, 185, 255), -1)
    # Zona highlight - soft light from top-left
    cv2.ellipse(img, (cx-170, cy-170), (120, 60), -35, 0, 360, (255, 250, 245, 90), -1)
    # Corona radiata - tiny cells around edge
    for i in range(28):
        ang = i * (2*math.pi/28)
        gx = int(cx + math.cos(ang)*315)
        gy = int(cy + math.sin(ang)*315)
        cv2.circle(img, (gx, gy), 18, (215, 200, 205, 200), -1)
    rgb = grain(img[:, :, :3], 5)
    img[:, :, :3] = rgb
    mask = np.zeros((S, S), dtype=np.uint8)
    cv2.circle(mask, (cx, cy), 335, 255, -1)
    img[:, :, 3] = mask
    cv2.imwrite(f"{OUT}/egg.png", img)
    print("Made realistic egg.png")

def make_sperm():
    # Realistic sperm: oval head with acrosome, midpiece, long thin tail
    SW, SH = 500, 220
    img = np.zeros((SH, SW, 4), dtype=np.uint8)
    bgr = np.zeros((SH, SW, 3), dtype=np.uint8)
    # Tail - tapered, natural curve
    pts = []
    for i in range(80):
        x = 30 + i * 3.5
        y = 110 + int(math.sin(i * 0.22) * 22 * (1 - i/120))
        pts.append((x, y))
    pts = np.array(pts, dtype=np.int32)
    for w, col in [(5, (180, 180, 180)), (3, (220, 220, 220)), (1, (255, 255, 255))]:
        cv2.polylines(bgr, [pts], False, col, w)
    # Midpiece - slightly thicker, mitochondrial sheath
    cv2.line(bgr, (305, 110), (340, 110), (200, 200, 200), 7)
    cv2.line(bgr, (305, 110), (340, 110), (235, 235, 235), 3)
    # Head - oval, 45x28, pointed front
    hx, hy = 380, 110
    cv2.ellipse(bgr, (hx, hy), (48, 28), 0, 0, 360, (210, 210, 215), -1)
    # Acrosome cap - darker front half
    cv2.ellipse(bgr, (hx+12, hy), (32, 26), 0, -70, 70, (175, 175, 185), -1)
    cv2.ellipse(bgr, (hx+12, hy), (32, 26), 0, -70, 70, (190, 190, 200), 2)
    # Nucleus inside head
    cv2.ellipse(bgr, (hx-5, hy), (28, 18), 0, 0, 360, (225, 225, 230), -1)
    # Highlight
    cv2.ellipse(bgr, (hx+5, hy-8), (18, 7), -15, 0, 360, (255, 255, 255), -1)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    _, alpha = cv2.threshold(gray, 10, 255, cv2.THRESH_BINARY)
    # Soften alpha edges
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
    img[:, :, 0:3] = bgr
    img[:, :, 3] = alpha
    cv2.imwrite(f"{OUT}/sperm.png", img)
    print("Made realistic sperm.png")

def make_tube_bg():
    # Realistic fallopian tube interior: deep pink tissue, folds, cilia, soft light
    img = np.zeros((H, W, 3), dtype=np.uint8)
    # Vertical gradient - darker edges, lighter center (tube lumen)
    for y in range(H):
        for x in range(W):
            dist_center = abs(x - W//2) / (W//2)
            base_b = int(115 - dist_center*30 + (y/H)*20)
            base_g = int(65 - dist_center*15 + (y/H)*15)
            base_r = int(130 - dist_center*20 + (y/H)*25)
            img[y, x] = (base_b, base_g, base_r)
    # Tissue folds - large soft vertical folds on sides
    overlay = img.copy()
    for side in [-1, 1]:
        for k in range(5):
            x0 = W//2 + side * (180 + k*45)
            pts = []
            for y in range(0, H, 20):
                x = x0 + int(math.sin(y*0.006 + k)*25)
                pts.append((x, y))
            pts = np.array(pts, dtype=np.int32)
            cv2.polylines(overlay, [pts], False, (90, 50, 95), 18)
            cv2.polylines(overlay, [pts], False, (140, 85, 115), 6)
    img = cv2.addWeighted(overlay, 0.55, img, 0.45, 0)
    # Fine cilia texture - small vertical strokes
    np.random.seed(7)
    for _ in range(2500):
        x = np.random.randint(0, W)
        y = np.random.randint(0, H)
        length = np.random.randint(4, 12)
        col = (100, 60, 95) if np.random.random() > 0.5 else (150, 95, 125)
        cv2.line(img, (x, y), (x, y+length), col, 1)
    img = cv2.GaussianBlur(img, (0, 0), 0.8)
    img = grain(img, 7)
    # Vignette - darker corners for depth
    vign = np.zeros((H, W), dtype=np.float32)
    cv2.ellipse(vign, (W//2, H//2), (W//2, H//2), 0, 0, 360, 1.0, -1)
    vign = cv2.GaussianBlur(vign, (0, 0), 200)
    for c in range(3):
        img[:, :, c] = (img[:, :, c].astype(np.float32) * (0.75 + 0.25*vign)).astype(np.uint8)
    cv2.imwrite(f"{OUT}/bg_flesh.png", img)
    print("Made realistic bg_flesh.png")

def make_zygote():
    # Realistic 2-cell / morula: dividing, granular, zona intact
    S = 700
    img = np.zeros((S, S, 4), dtype=np.uint8)
    cx, cy = 350, 350
    cv2.circle(img, (cx, cy), 330, (205, 195, 210, 255), -1)
    cv2.circle(img, (cx, cy), 320, (220, 210, 220, 255), -1)
    # Cells - 8 blastomeres, irregular spheres
    np.random.seed(99)
    for i in range(8):
        ang = i * (2*math.pi/8) + 0.2
        gx = int(cx + math.cos(ang)*110)
        gy = int(cy + math.sin(ang)*110)
        r = np.random.randint(75, 95)
        cv2.circle(img, (gx, gy), r, (185, 165, 175, 255), -1)
        cv2.circle(img, (gx, gy), r-12, (200, 180, 190, 255), -1)
        for _ in range(60):
            dx = np.random.randint(-r//2, r//2)
            dy = np.random.randint(-r//2, r//2)
            cv2.circle(img, (gx+dx, gy+dy), 2, (175, 155, 165, 180), -1)
    cv2.circle(img, (cx, cy), 330, (240, 230, 235, 255), 4)
    cv2.ellipse(img, (cx-170, cy-170), (110, 55), -35, 0, 360, (255, 250, 245, 70), -1)
    rgb = grain(img[:, :, :3], 5)
    img[:, :, :3] = rgb
    mask = np.zeros((S, S), dtype=np.uint8)
    cv2.circle(mask, (cx, cy), 335, 255, -1)
    img[:, :, 3] = mask
    cv2.imwrite(f"{OUT}/zygote.png", img)
    print("Made realistic zygote.png")

if __name__ == "__main__":
    make_egg()
    make_sperm()
    make_tube_bg()
    make_zygote()
    print("ALL REALISTIC ASSETS DONE")
