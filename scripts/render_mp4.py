import sys, os, cv2, numpy as np, math
base = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, base)
from simulation.router import get_simulation_for_topic

W, H, FPS = 720, 1280, 30
DURATION = 90
TITLE = "How Fertilization Works"

# Realistic palette - soft warm white, muted gold, deep red for X
CREAM = (235, 235, 230)
GOLD = (60, 180, 220)
DARK_RED = (40, 40, 180)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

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

def load_assets():
    bg = cv2.imread("assets/bg_flesh.png")
    egg = cv2.imread("assets/egg.png", cv2.IMREAD_UNCHANGED)
    sperm = cv2.imread("assets/sperm.png", cv2.IMREAD_UNCHANGED)
    zygote = cv2.imread("assets/zygote.png", cv2.IMREAD_UNCHANGED)
    return bg, egg, sperm, zygote

def overlay_png(base_img, png_img, x, y, scale=1.0, angle=0):
    if png_img is None:
        return base_img
    h, w = png_img.shape[:2]
    nw, nh = int(w * scale), int(h * scale)
    resized = cv2.resize(png_img, (nw, nh), interpolation=cv2.INTER_AREA)
    if angle != 0:
        M = cv2.getRotationMatrix2D((nw//2, nh//2), angle, 1.0)
        resized = cv2.warpAffine(resized, M, (nw, nh), borderValue=(0,0,0,0))
    x1, y1 = int(x - nw // 2), int(y - nh // 2)
    x2, y2 = x1 + nw, y1 + nh
    if x1 < 0 or y1 < 0 or x2 > base_img.shape[1] or y2 > base_img.shape[0]:
        return base_img
    if resized.shape[2] == 4:
        alpha = resized[:, :, 3] / 255.0
        for c in range(3):
            base_img[y1:y2, x1:x2, c] = (alpha * resized[:, :, c] + (1 - alpha) * base_img[y1:y2, x1:x2, c]).astype(np.uint8)
    else:
        base_img[y1:y2, x1:x2] = resized
    return base_img

def draw_frame(t, progress, bg, egg, sperm, zygote):
    img = bg.copy()
    # Soft top bar, not harsh black
    cv2.rectangle(img, (0, 0), (W, 60), (35, 25, 30), -1)
    (tw, th), _ = cv2.getTextSize(TITLE, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    cv2.putText(img, TITLE, ((W - tw) // 2, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, CREAM, 2)

    if t < 7:
        pulse = 1.0 + math.sin(t * 1.5) * 0.015
        overlay_png(img, egg, 360, 640, scale=0.95 * pulse)
        cv2.putText(img, "1 EGG", (300, 230), cv2.FONT_HERSHEY_SIMPLEX, 1.0, CREAM, 3)
    elif t < 14:
        # Sperm swimming, varied angles, tail wiggle
        for i in range(10):
            x = 90 + (i % 3) * 230 + int(math.sin(t*3 + i)*15)
            y = 380 + (i // 3) * 130 + int(math.cos(t*2 + i)*10)
            ang = -8 + math.sin(t*2 + i)*6
            overlay_png(img, sperm, x, y, scale=0.55, angle=ang)
        cv2.putText(img, "300 MILLION", (195, 230), cv2.FONT_HERSHEY_SIMPLEX, 1.0, CREAM, 3)
    elif t < 24:
        prog = (t - 14) / 10
        for i in range(6):
            x = int(70 + prog * 560)
            y = 470 + i * 70 + int(math.sin(t*3 + i)*8)
            overlay_png(img, sperm, x, y, scale=0.6, angle=math.sin(t*3+i)*5)
        cv2.putText(img, "THE LONG TUBE", (185, 230), cv2.FONT_HERSHEY_SIMPLEX, 1.0, CREAM, 3)
    elif t < 33:
        for i in range(2):
            overlay_png(img, sperm, 170 + i*160, 500, scale=0.6, angle=0)
        for i in range(4):
            x = 410 + (i % 2) * 110
            y = 470 + (i // 2) * 130
            # Faded sperm + X - realistic loss
            overlay_png(img, sperm, x, y, scale=0.45, angle=35)
            cv2.putText(img, "X", (x+20, y+10), cv2.FONT_HERSHEY_SIMPLEX, 1.1, DARK_RED, 3)
        cv2.putText(img, "MOST DON'T MAKE IT", (130, 230), cv2.FONT_HERSHEY_SIMPLEX, 0.95, CREAM, 3)
    elif t < 43:
        overlay_png(img, egg, 480, 640, scale=0.85)
        prog = (t - 33) / 10
        sx = int(60 + prog * 270)
        if sx > 330:
            sx = 330
        # Sperm approaches head-first, slight angle
        overlay_png(img, sperm, sx, 640, scale=0.6, angle=0)
        if prog > 0.85:
            # Penetration glow - soft, not cartoon yellow circle
            cv2.circle(img, (360, 640), 45, (180, 200, 230), -1)
            cv2.circle(img, (360, 640), 30, (210, 220, 240), -1)
        cv2.putText(img, "ONE BREAKS THROUGH", (105, 230), cv2.FONT_HERSHEY_SIMPLEX, 0.95, CREAM, 3)
    elif t < 52:
        overlay_png(img, egg, 360, 640, scale=0.95)
        # Zona hardening - subtle ring, not yellow block
        cv2.circle(img, (360, 640), 285, (230, 225, 230), 4)
        cv2.putText(img, "LOCKED!", (270, 230), cv2.FONT_HERSHEY_SIMPLEX, 1.0, CREAM, 3)
    elif t < 66:
        overlay_png(img, zygote, 360, 640, scale=0.95)
        stage = int((t - 52) / 4.5)
        lab = "1 CELL" if stage < 1 else "2 CELLS" if stage < 2 else "DIVIDING"
        cv2.putText(img, lab, (270, 230), cv2.FONT_HERSHEY_SIMPLEX, 1.0, CREAM, 3)
    elif t < 76:
        # Uterus - soft pink shape behind
        cv2.ellipse(img, (550, 640), (150, 120), 0, 0, 360, (135, 85, 115), -1)
        cv2.ellipse(img, (550, 640), (130, 100), 0, 0, 360, (150, 100, 130), -1)
        cx = int(110 + (t - 66) * 42)
        overlay_png(img, zygote, cx, 640, scale=0.55)
        cv2.putText(img, "TRAVELLING...", (200, 230), cv2.FONT_HERSHEY_SIMPLEX, 1.0, CREAM, 3)
    else:
        overlay_png(img, egg, 360, 640, scale=0.95)
        cv2.circle(img, (360, 640), 60, (220, 225, 235), -1)
        cv2.circle(img, (360, 640), 40, (240, 240, 245), -1)
        cv2.putText(img, "NEW LIFE BEGUN", (155, 230), cv2.FONT_HERSHEY_SIMPLEX, 1.0, CREAM, 3)

    phrase = get_phrase(t)
    (tw2, th2), _ = cv2.getTextSize(phrase, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    x2 = (W - tw2) // 2
    y2 = H - 180
    # Softer caption bar - dark translucent look
    cv2.rectangle(img, (x2 - 14, y2 - th2 - 10), (x2 + tw2 + 14, y2 + 10), (35, 25, 30), -1)
    cv2.putText(img, phrase, (x2, y2), cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 2)
    bar_y = H - 40
    cv2.rectangle(img, (0, bar_y), (W, H), (35, 25, 30), -1)
    cv2.rectangle(img, (0, bar_y), (int(W * progress), H), (70, 170, 210), -1)
    if progress > 0.96:
        cv2.putText(img, "FOLLOW FOR MORE", (195, H - 100), cv2.FONT_HERSHEY_SIMPLEX, 0.9, GOLD, 3)
    return img

def render_mp4(title, out="output.mp4", duration=DURATION):
    bg, egg, sperm, zygote = load_assets()
    print("Realistic assets loaded")
    writer = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    total = int(duration * FPS)
    for i in range(total):
        t = i / FPS
        progress = i / total
        img = draw_frame(t, progress, bg, egg, sperm, zygote)
        writer.write(img)
        if i % 500 == 0:
            print(f"Frame {i}/{total} - {int(t)}s - {get_phrase(t)}")
    writer.release()
    print("Saved:", out)
    return out

if __name__ == "__main__":
    render_mp4("How Fertilization Works", "fertilization_repo_only_90s.mp4", DURATION)
    print("REALISTIC MP4 OK")
