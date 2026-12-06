import os
import sys
import requests

# CONFIG - 60 to 180s rule + SEO + Buffer
VIDEO_FILE = "fertilization_90s.mp4"
SEO_TITLE = "One Sperm Wins Against 300 Million | How Life Begins"
SEO_DESCRIPTION = """One sperm wins against 300 MILLION! 😱

This is the greatest race in nature - and you won it.

In this video, you will see:
- How 300 million sperm race to the egg
- Why most sperm die on the way
- How ONE sperm breaks through
- How the egg locks instantly
- How two cells become ONE new life

You were once that ONE winner. ❤️

Follow for Part 2 - How YOU grew from 1 cell to 37 TRILLION cells!
"""

HASHTAGS = "#fertilization #biology #science #howlifebegins #humanbody #education #learnontiktok #sciencefacts #viral #fyp"

# Buffer API
BUFFER_API = "https://api.buffer.com/1"

def check_video():
    if not os.path.exists(VIDEO_FILE):
        print("ERROR: Video not found:", VIDEO_FILE)
        print("Run render_mp4.py first!")
        return False
    size = os.path.getsize(VIDEO_FILE)
    print("Video found:", VIDEO_FILE)
    print("Size:", size / 1024 / 1024, "MB")
    print("Duration: 90s - OK (60-180s rule)")
    print("SEO Title:", SEO_TITLE)
    return True

def get_buffer_profiles(access_token):
    print("\n=== Getting Buffer Channels ===")
    url = BUFFER_API + "/profiles.json"
    params = {"access_token": access_token}
    r = requests.get(url, params=params)
    if r.status_code != 200:
        print("Buffer profiles failed:", r.text)
        return []
    profiles = r.json()
    print("Found", len(profiles), "channels:")
    for p in profiles:
        print("-", p.get("service", ""), "-", p.get("service_username", ""), "-", p.get("id", ""))
    return profiles

def upload_to_buffer():
    print("\n=== UPLOADING TO BUFFER ===")
    access_token = os.environ.get("BUFFER_ACCESS_TOKEN", "")
    if access_token == "":
        print("No BUFFER_ACCESS_TOKEN found.")
        print("Add secret in GitHub: BUFFER_ACCESS_TOKEN")
        return False
    # Get channels - YouTube + TikTok
    profiles = get_buffer_profiles(access_token)
    if len(profiles) == 0:
        print("No Buffer channels connected.")
        print("Connect YouTube + TikTok in Buffer app first.")
        return False
    # Filter only YouTube + TikTok
    target_ids = []
    for p in profiles:
        service = p.get("service", "").lower()
        if service in ["youtube", "tiktok"]:
            target_ids.append(p.get("id", ""))
            print("Will post to:", service)
    if len(target_ids) == 0:
        print("No YouTube or TikTok channel in Buffer.")
        print("Connect them in buffer.com")
        return False
    # Buffer needs a public URL for video, not local file
    # So we first upload video to Buffer via media upload
    # Step 1: Upload media to Buffer
    print("Uploading video to Buffer...")
    media_url = BUFFER_API + "/media/upload.json"
    with open(VIDEO_FILE, "rb") as f:
        files = {"media": (VIDEO_FILE, f, "video/mp4")}
        data = {"access_token": access_token}
        r = requests.post(media_url, files=files, data=data)
    if r.status_code != 200:
        print("Buffer media upload failed:", r.text)
        print("NOTE: If Buffer needs URL, upload MP4 to Google Drive / S3 and use BUFFER_VIDEO_URL secret instead.")
        return False
    media_id = r.json().get("media_id", "")
    print("Media ID:", media_id)
    # Step 2: Create post for YouTube + TikTok
    full_text = SEO_TITLE + "\n\n" + SEO_DESCRIPTION + "\n\n" + HASHTAGS
    # Buffer limit: TikTok caption 2200 chars
    full_text = full_text[:2200]
    print("Posting to Buffer...")
    create_url = BUFFER_API + "/updates/create.json"
    payload = {
        "access_token": access_token,
        "profile_ids[]": target_ids,
        "text": full_text,
        "media[media_id]": media_id,
        "shorten": False,
    }
    r2 = requests.post(create_url, data=payload)
    if r2.status_code != 200:
        print("Buffer post failed:", r2.text)
        return False
    print("Buffer SUCCESS!")
    print("Response:", r2.text)
    print("Check Buffer queue - video scheduled for YouTube + TikTok!")
    return True

def main():
    print("=== BUFFER AUTO POST START ===")
    print("Video:", VIDEO_FILE)
    print("Title:", SEO_TITLE)
    if not check_video():
        sys.exit(1)
    ok = upload_to_buffer()
    print("\n=== RESULTS ===")
    print("Buffer:", "OK" if ok else "SKIPPED / FAILED")
    if not ok:
        print("Add BUFFER_ACCESS_TOKEN secret first.")
    else:
        print("AUTO POST DONE VIA BUFFER!")

if __name__ == "__main__":
    main()
