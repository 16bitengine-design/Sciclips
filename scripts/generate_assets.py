import numpy as np
import cv2
import os
import math
import random

OUT = "assets"
os.makedirs(OUT, exist_ok=True)
W, H = 720, 1280

def grain(img, strength=5):
    noise = np.random.randint(-strength, strength, img.shape, dtype=np.int16)
    return np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)

def make_egg():
    S = 600
    img = np.zeros((S, S, 4), dtype=np.uint8)
    cv2.circle(img, (300, 300), 295, (185, 165, 245, 255), -1)
    cv2.circle(img, (300, 300), 240, (200, 180, 250, 255), -1)
    cv2.circle(img, (300, 300), 170, (210, 195, 255, 255), -1)
    cv2.circle(img, (300, 300), 95, (220, 200, 250, 255), -1)
    cv2.circle(img, (300, 300), 60, (205, 180, 240, 255), -1)
    cv2.circle(img, (300, 300), 295, (255, 240, 235, 255), 6)
    cv2.circle(img, (300, 300), 282, (255, 220, 210, 255), 3)
    cv2.ellipse(img, (200, 180), (90, 45), -30, 0, 360, (255, 250, 245, 200), -1)
    rgb = grain(img[:, :, :3], 5)
    img[:, :, :3] = rgb
    mask = np.zeros((S, S), dtype=np.uint8)
    cv2.circle(mask, (300, 300), 295, 255, -1)
    img[:, :, 3] = mask
    cv2.imwrite(f"{OUT}/egg.png", img)
    print("Made egg.png - transparent")

def make_sperm():
    SW, SH = 400, 200
    img = np.zeros((SH, SW, 4), dtype=np.uint8)
    bgr = np.zeros((SH, SW, 3), dtype=np.uint8)
    pts = []
    for i in range(61):
        x = 40 + i * 4
        y = 100 + int(math.sin(i * 0.28) * 16)
        pts.append((x, y))
    pts = np.array(pts, dtype=np.int32)
    cv2.polylines(bgr, [pts], False, (230, 230, 230), 7)
    cv2.polylines(bgr, [pts], False, (255, 255, 255), 3)
    hx, hy = 310, 100
    cv2.ellipse(bgr, (hx, hy), (38, 24), 0, 0, 360, (240, 240, 240), -1)
    cv2.ellipse(bgr, (hx + 8, hy - 6), (18, 10), -20, 0, 360, (255, 255, 255), -1)
    cv2.circle(bgr, (hx + 12, hy), 4, (40, 40, 40), -1)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    _, alpha = cv2.threshold(gray, 10, 255, cv2.THRESH_BINARY)
    img[:, :, 0:3] = bgr
    img[:, :, 3] = alpha
    cv2.imwrite(f"{OUT}/sperm.png", img)
    print("Made sperm.png - single head")

def make_tube_bg():
    img = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        r = y / H
        b = int(90 + r * 25)
        g = int(55 + r * 25)
        rr = int(145 + r * 35)
        img[y, :] = (b, g, rr)
    overlay = img.copy()
    np.random.seed(12)
    for k in range(6):
        y0 = random.randint(100, H - 100)
        pts = []
        for x in range(0, W, 20):
            y = y0 + int(math.sin(x * 0.008 + k) * 60) + int(math.sin(x * 0.02 + k * 2) * 15)
            pts.append((x, y))
        pts = np.array(pts, dtype=np.int32)
        cv2.polylines(overlay, [pts], False, (70, 45, 110), 2)
    img = cv2.addWeighted(overlay, 0.5, img, 0.5, 0)
    img = cv2.GaussianBlur(img, (0, 0), 1.2)
    img = grain(img, 6)
    cv2.imwrite(f"{OUT}/bg_flesh.png", img)
    print("Made bg_flesh.png - smooth")

def make_zygote():
    S = 600
    img = np.zeros((S, S, 4), dtype=np.uint8)
    cv2.circle(img, (300, 300), 295, (200, 180, 250, 255), -1)
    cv2.circle(img, (300, 300), 270, (210, 195, 255, 255), -1)
    for i in range(8):
        ang = i * 0.785
        gx = int(300 + math.cos(ang) * 95)
        gy = int(300 + math.sin(ang) * 95)
        cv2.circle(img, (gx, gy), 68, (180, 160, 240, 255), -1)
        cv2.circle(img, (gx, gy), 55, (200, 180, 250, 255), -1)
        cv2.circle(img, (gx, gy), 22, (225, 210, 255, 255), -1)
    cv2.circle(img, (300, 300), 295, (255, 240, 235, 255), 6)
    rgb = grain(img[:, :, :3], 5)
    img[:, :, :3] = rgb
    mask = np.zeros((S, S), dtype=np.uint8)
    cv2.circle(mask, (300, 300), 295, 255, -1)
    img[:, :, 3] = mask
    cv2.imwrite(f"{OUT}/zygote.png", img)
    print("Made zygote.png - transparent")

if __name__ == "__main__":
    make_egg()
    make_sperm()
    make_tube_bg()
    make_zygote()
    print("ALL ASSETS DONE - transparent, fixed")
