import os
import sys
import cv2

VIDEO_FILE = "fertilization_90s.mp4"
MIN_DURATION = 60
MAX_DURATION = 180
REQUIRED_W = 720
REQUIRED_H = 1280
REQUIRED_FPS = 30

def check_quality():
    print("=== QUALITY CHECK ===")
    if not os.path.exists(VIDEO_FILE):
        print("FAIL: Video not found:", VIDEO_FILE)
        return False
    size_mb = os.path.getsize(VIDEO_FILE) / 1024 / 1024
    print("File:", VIDEO_FILE)
    print("Size:", round(size_mb, 2), "MB")
    cap = cv2.VideoCapture(VIDEO_FILE)
    if not cap.isOpened():
        print("FAIL: Cannot open video")
        return False
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total / fps if fps > 0 else 0
    cap.release()
    print("Resolution:", w, "x", h)
    print("FPS:", fps)
    print("Frames:", total)
    print("Duration:", round(duration, 1), "seconds")
    passed = True
    # 1. Duration 60-180s
    if duration < MIN_DURATION or duration > MAX_DURATION:
        print("FAIL: Duration must be 60-180s, got", duration)
        passed = False
    else:
        print("PASS: Duration 60-180s")
    # 2. Resolution 720x1280 for Shorts / TikTok
    if w != REQUIRED_W or h != REQUIRED_H:
        print("FAIL: Resolution must be 720x1280, got", w, "x", h)
        passed = False
    else:
        print("PASS: Resolution 720x1280 - Vertical")
    # 3. FPS
    if fps < 24:
        print("FAIL: FPS too low:", fps)
        passed = False
    else:
        print("PASS: FPS OK")
    # 4. File size - not empty, not too small
    if size_mb < 1:
        print("FAIL: File too small, likely blank video")
        passed = False
    else:
        print("PASS: File size OK")
    # 5. Check first frame is not black
    cap2 = cv2.VideoCapture(VIDEO_FILE)
    ret, frame = cap2.read()
    cap2.release()
    if ret:
        mean_brightness = frame.mean()
        print("First frame brightness:", round(mean_brightness, 1))
        if mean_brightness < 5:
            print("FAIL: First frame is black - hook missing")
            passed = False
        else:
            print("PASS: First frame not black - hook visible")
    if passed:
        print("\nQUALITY: PASSED - Ready for YOUR human review")
    else:
        print("\nQUALITY: FAILED - Do NOT post")
    return passed

if __name__ == "__main__":
    ok = check_quality()
    if not ok:
        sys.exit(1)
    print("Next: Watch the video and approve manually")
