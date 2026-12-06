import sys, os, cv2, numpy as np, math
base = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, base)
from simulation.router import get_simulation_for_topic

W, H, FPS = 720, 1280, 30
DURATION = 90
TITLE = "How Fertilization Works"

YELLOW = (0, 255, 255)
RED = (0, 60, 255)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PROGRESS_COLOR = (0, 150, 255)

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

def overlay_png(base_img, png_img, x, y, scale=1.0):
    if png_img is None:
        return base_img
    h, w = png_img.shape[:2]
    nw, nh = int(w * scale), int(h * scale)
    resized = cv2.resize(png_img, (nw, nh), interpolation=cv2.INTER_AREA)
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
    cv2.rectangle(img, (0, 0), (W, 60), BLACK, -1)
    (tw, th), _ = cv2.getTextSize(TITLE, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    cv2.putText(img, TITLE, ((W - tw) // 2, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 2)

    if t < 7:
        pulse = 1.0 + math.sin(t * 2) * 0.02
        overlay_png(img, egg, 360, 620, scale=1.0 * pulse)
        cv2.putText(img, "1 EGG", (300, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1, YELLOW, 4)
    elif t < 14:
        for i in range(12):
            x = 100 + (i % 3) * 220
            y = 380 + (i // 3) * 120
            overlay_png(img, sperm, x, y, scale=0.7)
        cv2.putText(img, "300 MILLION", (200, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1, YELLOW, 4)
    elif t < 24:
        prog = (t - 14) / 10
        for i in range(6):
            x = int(80 + prog * 550)
            y = 480 + i * 65
            overlay_png(img, sperm, x, y, scale=0.8)
        cv2.putText(img, "THE LONG TUBE", (190, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, YELLOW, 4)
    elif t < 33:
        for i in range(2):
            overlay_png(img, sperm, 180 + i * 150, 500, scale=0.8)
        for i in range(4):
            x = 400 + (i % 2) * 120
            y = 480 + (i // 2) * 140
            cv2.putText(img, "X", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.3, RED, 4)
        cv2.putText(img, "MOST DON'T MAKE IT", (130, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, RED, 4)
    elif t < 43:
        overlay_png(img, egg, 480, 620, scale=0.9)
        prog = (t - 33) / 10
        sx = int(50 + prog * 280)
        if sx > 340:
            sx = 340
        overlay_png(img, sperm, sx, 620, scale=0.9)
        if prog > 0.8:
            cv2.circle(img, (350, 620), 30, YELLOW, -1)
        cv2.putText(img, "ONE BREAKS THROUGH", (110, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, YELLOW, 4)
    elif t < 52:
        overlay_png(img, egg, 360, 620, scale=1.0)
        cv2.rectangle(img, (320, 560), (400, 620), YELLOW, -1)
        cv2.circle(img, (360, 555), 28, YELLOW, 5)
        cv2.circle(img, (360, 590), 12, (60, 40, 80), -1)
        cv2.putText(img, "LOCKED!", (260, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1, YELLOW, 4)
    elif t < 66:
        overlay_png(img, zygote, 360, 620, scale=1.0)
        stage = int((t - 52) / 4.5)
        if stage < 1:
            lab = "1 CELL"
        elif stage < 2:
            lab = "2 CELLS"
        else:
            lab = "DIVIDING"
        cv2.putText(img, lab, (270, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1, YELLOW, 4)
    elif t < 76:
        cv2.ellipse(img, (550, 620), (140, 110), 0, 0, 360, (180, 130, 210), -1)
        cx = int(100 + (t - 66) * 45)
        overlay_png(img, zygote, cx, 620, scale=0.6)
        cv2.putText(img, "TRAVELLING...", (200, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, YELLOW, 4)
    else:
        overlay_png(img, egg, 360, 620, scale=1.0)
        cv2.circle(img, (360, 620), 60, (220, 255, 255), -1)
        cv2.putText(img, "NEW LIFE BEGUN", (160, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, YELLOW, 4)

    phrase = get_phrase(t)
    (tw2, th2), _ = cv2.getTextSize(phrase, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    x2 = (W - tw2) // 2
    y2 = H - 180
    cv2.rectangle(img, (x2 - 14, y2 - th2 - 10), (x2 + tw2 + 14, y2 + 10), BLACK, -1)
    cv2.putText(img, phrase, (x2, y2), cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 2)
    bar_y = H - 40
    cv2.rectangle(img, (0, bar_y), (W, H), BLACK, -1)
    cv2.rectangle(img, (0, bar_y), (int(W * progress), H), PROGRESS_COLOR, -1)
    if progress > 0.96:
        cv2.putText(img, "FOLLOW FOR MORE", (200, H - 100), cv2.FONT_HERSHEY_SIMPLEX, 0.9, YELLOW, 3)
    return img

def render_mp4(title, out="output.mp4", duration=DURATION):
    bg, egg, sperm, zygote = load_assets()
    print("Assets loaded from assets/ - all in repo")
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
    print("REPO-ONLY MP4 OK")
