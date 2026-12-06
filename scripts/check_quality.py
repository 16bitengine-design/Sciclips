import os
import sys
import glob
import cv2

MIN_DURATION = 60
MAX_DURATION = 180
REQUIRED_W = 720
REQUIRED_H = 1280

def find_video():
    # Find any mp4 in current folder - no hardcoded name
    files = glob.glob("*.mp4")
    if len(files) == 0:
        return None
    # Pick the biggest one - that's the real video
    files.sort(key=lambda x: os.path.getsize(x), reverse=True)
    return files[0]

def check_quality():
    print("=== QUALITY CHECK ===")
    video_file = find_video()
    if video_file is None:
        print("FAIL: No MP4 found in folder")
        print("Files in folder:", os.listdir("."))
        return False
    print("Checking:", video_file)
    size_mb = os.path.getsize(video_file) / 1024 / 1024
    print("File:", video_file)
    print("Size:", round(size_mb, 2), "MB")
    cap = cv2.VideoCapture(video_file)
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
    if duration < MIN_DURATION or duration > MAX_DURATION:
        print("FAIL: Duration must be 60-180s, got", duration)
        passed = False
    else:
        print("PASS: Duration 60-180s")
    if w != REQUIRED_W or h != REQUIRED_H:
        print("FAIL: Resolution must be 720x1280, got", w, "x", h)
        passed = False
    else:
        print("PASS: Resolution 720x1280 - Vertical")
    if fps < 24:
        print("FAIL: FPS too low:", fps)
        passed = False
    else:
        print("PASS: FPS OK")
    if size_mb < 1:
        print("FAIL: File too small, likely blank video")
        passed = False
    else:
        print("PASS: File size OK")
    cap2 = cv2.VideoCapture(video_file)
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
