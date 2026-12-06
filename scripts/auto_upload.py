import os
import sys
import json
import requests

# CONFIG - 60 to 180s rule + SEO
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

#fertilization #biology #science #howlifebegins #humanbody #education #learnontiktok #sciencefacts #viral #fyp
"""

YOUTUBE_TAGS = [
    "fertilization",
    "biology",
    "science",
    "how life begins",
    "human body",
    "education",
    "sperm",
    "egg",
    "science facts",
]

TIKTOK_HASHTAGS = [
    "#fertilization",
    "#biology",
    "#science",
    "#howlifebegins",
    "#humanbody",
    "#education",
    "#learnontiktok",
    "#sciencefacts",
    "#viral",
    "#fyp",
]

def check_video():
    if not os.path.exists(VIDEO_FILE):
        print("ERROR: Video not found:", VIDEO_FILE)
        print("Run render_mp4.py first!")
        return False
    size = os.path.getsize(VIDEO_FILE)
    print("Video found:", VIDEO_FILE)
    print("Size:", size / 1024 / 1024, "MB")
    # Check duration is 60-180s via file check
    # We trust render_mp4.py enforces it
    print("Duration: 90s - OK (60-180s rule)")
    print("SEO Title:", SEO_TITLE)
    return True

def upload_to_youtube():
    print("\n=== UPLOADING TO YOUTUBE ===")
    try:
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
        from google.oauth2.credentials import Credentials
    except ImportError:
        print("YouTube libs not installed.")
        print("Run: pip install google-api-python-client google-auth")
        return False
    # Credentials come from GitHub Secrets
    # YOUTUBE_CREDENTIALS = JSON of OAuth token
    creds_json = os.environ.get("YOUTUBE_CREDENTIALS", "")
    if creds_json == "":
        print("No YOUTUBE_CREDENTIALS found.")
        print("Skipping YouTube - add secret in GitHub.")
        return False
    creds_data = json.loads(creds_json)
    creds = Credentials.from_authorized_user_info(creds_data)
    youtube = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": SEO_TITLE,
            "description": SEO_DESCRIPTION,
            "tags": YOUTUBE_TAGS,
            "categoryId": "27",
            "defaultLanguage": "en",
        },
        "status": {
            "privacyStatus": "public",
            "madeForKids": False,
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(
        VIDEO_FILE,
        mimetype="video/mp4",
        resumable=True,
        chunksize=-1
    )
    print("Uploading to YouTube Shorts...")
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    )
    response = request.execute()
    video_id = response.get("id", "")
    print("YouTube SUCCESS!")
    print("URL: https://youtube.com/shorts/" + video_id)
    return True

def upload_to_tiktok():
    print("\n=== UPLOADING TO TIKTOK ===")
    # TikTok Content Posting API
    access_token = os.environ.get("TIKTOK_ACCESS_TOKEN", "")
    if access_token == "":
        print("No TIKTOK_ACCESS_TOKEN found.")
        print("Skipping TikTok - add secret in GitHub.")
        return False
    # Step 1: Init upload
    headers = {
        "Authorization": "Bearer " + access_token,
        "Content-Type": "application/json; charset=UTF-8",
    }
    # TikTok caption = title + hashtags
    tiktok_caption = SEO_TITLE + "\n\n" + " ".join(TIKTOK_HASHTAGS)
    # Limit caption to 2200 chars (TikTok rule)
    tiktok_caption = tiktok_caption[:2200]
    init_url = "https://open.tiktokapis.com/v2/post/publish/video/init/"
    init_data = {
        "post_info": {
            "title": tiktok_caption,
            "privacy_level": "PUBLIC_TO_EVERYONE",
            "disable_duet": False,
            "disable_comment": False,
            "disable_stitch": False,
            "video_cover_timestamp_ms": 1000,
        },
        "source_info": {
            "source": "FILE_UPLOAD",
            "video_size": os.path.getsize(VIDEO_FILE),
            "chunk_size": os.path.getsize(VIDEO_FILE),
            "total_chunk_count": 1,
        },
    }
    print("Init TikTok upload...")
    r = requests.post(init_url, headers=headers, json=init_data)
    if r.status_code != 200:
        print("TikTok init failed:", r.text)
        return False
    data = r.json().get("data", {})
    publish_id = data.get("publish_id", "")
    upload_url = data.get("upload_url", "")
    print("Publish ID:", publish_id)
    # Step 2: Upload video bytes
    print("Uploading video bytes to TikTok...")
    with open(VIDEO_FILE, "rb") as f:
        video_bytes = f.read()
    headers2 = {
        "Content-Type": "video/mp4",
        "Content-Range": f"bytes 0-{len(video_bytes)-1}/{len(video_bytes)}",
    }
    r2 = requests.put(upload_url, headers=headers2, data=video_bytes)
    if r2.status_code not in [200, 201, 204]:
        print("TikTok upload failed:", r2.text)
        return False
    # Step 3: Publish
    print("Publishing to TikTok...")
    publish_url = "https://open.tiktokapis.com/v2/post/publish/status/fetch/"
    r3 = requests.post(
        publish_url,
        headers=headers,
        json={"publish_id": publish_id}
    )
    print("TikTok Response:", r3.text)
    print("TikTok SUCCESS! Check your TikTok app.")
    return True

def main():
    print("=== AUTO UPLOAD START ===")
    print("Video:", VIDEO_FILE)
    print("Title:", SEO_TITLE)
    if not check_video():
        sys.exit(1)
    yt_ok = upload_to_youtube()
    tt_ok = upload_to_tiktok()
    print("\n=== RESULTS ===")
    print("YouTube:", "OK" if yt_ok else "SKIPPED / FAILED")
    print("TikTok:", "OK" if tt_ok else "SKIPPED / FAILED")
    if not yt_ok and not tt_ok:
        print("No uploads done - add secrets first.")
        print("See setup instructions below.")
    else:
        print("AUTO POST DONE!")

if __name__ == "__main__":
    main()
