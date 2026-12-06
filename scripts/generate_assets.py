import numpy as np
import cv2
import os
import math
import random

OUT = "assets"
os.makedirs(OUT, exist_ok=True)
W, H = 720, 1280

def grain(img, strength=8):
    noise = np.random.randint(-strength, strength, img.shape, dtype=np.int16)
    return np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)

def radial_glow(size, color_center, color_edge):
    img = np.zeros((size, size, 3), dtype=np.uint8)
    c = size // 2
    for y in range(size):
        for x in range(size):
            d = math.sqrt((x-c)**2 + (y-c)**2) / c
            if d > 1: d = 1
            b = int(color_center[0] + (color_edge[0]-color_center[0])*d)
            g = int(color_center[1] + (color_edge[1]-color_center[1])*d)
            r = int(color_center[2] + (color_edge[2]-color_center[2])*d)
            img[y, x] = (b, g, r)
    return img

def make_egg():
    S = 600
    img = radial_glow(S, (250, 210, 195), (180, 120, 115))
    np.random.seed(7)
    for _ in range(3000):
        ang = random.random()*2*math.pi
        dist = random.random()*280
        x = int(300 + math.cos(ang)*dist)
        y = int(300 + math.sin(ang)*dist)
        if 0 <= x < S and 0 <= y < S:
            shade = random.randint(-30, 30)
            img[y, x] = np.clip(img[y, x].astype(int) + shade, 0, 255)
    cv2.circle(img, (300, 300), 95, (255, 235, 220), -1)
    cv2.circle(img, (300, 300), 60, (235, 175, 165), -1)
    cv2.circle(img, (300, 300), 295, (255, 240, 225), 8)
    cv2.circle(img, (300, 300), 285, (255, 220, 200), 3)
    cv2.ellipse(img, (200, 180), (90, 45), -30, 0, 360, (255, 250, 240), -1)
    img = grain(img, 6)
    cv2.imwrite(f"{OUT}/egg.png", img)
    print("Made egg.png")

def make_sperm():
    S_W, S_H = 400, 200
    img = np.zeros((S_H, S_W, 4), dtype=np.uint8)
    pts = []
    for i in range(60):
        x = 350 - i*5
        y = 100 + int(math.sin(i*0.35)*18*(i/60+0.3))
        pts.append((x, y))
    pts = np.array(pts, dtype=np.int32)
    bgr = np.zeros((S_H, S_W, 3), dtype=np.uint8)
    cv2.polylines(bgr, [pts], False, (200, 195, 190), 8)
    cv2.polylines(bgr, [pts], False, (250, 245, 240), 3)
    cv2.ellipse(bgr, (360, 100), (35, 22), 0, 0, 360, (230, 220, 215), -1)
    cv2.ellipse(bgr, (370, 95), (16, 10), -20, 0, 360, (255, 255, 255), -1)
    cv2.circle(bgr, (350, 98), 4, (40, 40, 40), -1)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    _, alpha = cv2.threshold(gray, 10, 255, cv2.THRESH_BINARY)
    img[:, :, 0:3] = bgr
    img[:, :, 3] = alpha
    cv2.imwrite(f"{OUT}/sperm.png", img)
    print("Made sperm.png")

def make_tube_bg():
    img = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        r = y / H
        b = int(70 + r*35)
        g = int(40 + r*35)
        rr = int(110 + r*50)
        img[y, :] = (b, g, rr)
    np.random.seed(12)
    for _ in range(40):
        x0 = random.randint(0, W)
        y0 = random.randint(0, H)
        pts = []
        for i in range(20):
            x = x0 + i*15 + random.randint(-20, 20)
            y = y0 + i*10 + random.randint(-15, 15)
            pts.append((x, y))
        pts = np.array(pts, dtype=np.int32)
        cv2.polylines(img, [pts], False, (90, 50, 70), 2)
    img = grain(img, 10)
    cv2.imwrite(f"{OUT}/bg_flesh.png", img)
    print("Made bg_flesh.png")

def make_zygote():
    S = 600
    img = radial_glow(S, (250, 210, 200), (190, 140, 130))
    cv2.circle(img, (300, 300), 270, (245, 200, 190), -1)
    for i in range(8):
        ang = i * 0.785
        gx = int(300 + math.cos(ang)*95)
        gy = int(300 + math.sin(ang)*95)
        cv2.circle(img, (gx, gy), 68, (255, 180, 140), -1)
        cv2.circle(img, (gx, gy), 55, (255, 200, 170), -1)
        cv2.circle(img, (gx, gy), 22, (255, 220, 200), -1)
    img = grain(img, 6)
    cv2.imwrite(f"{OUT}/zygote.png", img)
    print("Made zygote.png")

if __name__ == "__main__":
    make_egg()
    make_sperm()
    make_tube_bg()
    make_zygote()
    print("ALL ASSETS DONE - in assets/ folder, in repo")
