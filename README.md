# Sciclips

Automated science-video production and publishing. Everything runs in GitHub Actions; nothing needs to run on your own computer.

## How it works

1. **Topics.** `topics/topic_queue.json` is the waiting list; each topic has a record in `topics/records/`. When the queue runs low, the topic scout (`scripts/scout_topic.py`) writes new records. The channel takes turns between subjects (biology, technology, physics, engineering, chemistry, space, nature, sports, science, agriculture, psychology, earth science): the scout is told which subject has the fewest topics waiting and was made longest ago, it starts from an unused idea in `config/topic_bank.json` for that subject, and production always picks the waiting topic whose subject was made longest ago.
2. **Script and pictures.** `content/core.py` writes the script and storyboard (with an optional free AI writer, and a template writer as a backup). `animation/` draws the scenes.
3. **Voice.** `audio/audio_core.py` narrates with Kokoro-82M (the `deep_american` radio-presenter profile) and mixes quiet music. There is no robotic fallback voice: if Kokoro is not available the video is made with subtitles only and is never published.
4. **Finished video.** `scripts/produce_video.py` joins the scenes, burns in subtitles, and writes the thumbnail and description (real sources go in the description, never inside the video).
5. **Publishing.** `scripts/auto_run.py` checks everything, then publishes through Buffer to YouTube and TikTok. The video file is hosted as a public GitHub Release asset so Buffer can fetch it.

## How the pictures work

Each topic has its own picture plan (`scene_plan` in its record). Besides rectangles, circles, lines, arrows and text, a plan can use moving parts that show the mechanism itself: `molecules` (many real water molecules, drawn with their two hydrogens, or plain dots such as minerals, streaming up, down, left or right, e.g. water climbing a tube or minerals entering a root), `chain` (molecules holding hands as they travel), `flow` (single particles along a path), `swarm` (jiggling dots), `rise` (a water level climbing) and arrows with `"draw": true`. A plan may set `stage_h` (up to 170) for tall pictures. The topic scout must produce a demo that moves and an explain view with drawn arrows, and its wording is checked for hard words: each one must be explained in the same sentence, with at most three per topic.

## Workflows (the Actions tab)

| Workflow | What it does |
| --- | --- |
| Automatic production | Runs twice a day: makes and publishes the next video. Switch it off or into rehearsal in `config/automation.json`. |
| Manual production | Makes one chosen topic on request; nothing is published. |
| Topic scout | Refills the topic queue. Never publishes. |
| Voice samples | Lets you hear the narrator voice profiles. |
| Tests | Runs the automatic tests on every change. |
| Apply update | Upload `update.zip` to the repository root, then run this: it unpacks, tests, and saves only if every test passes. |

## Secrets needed (Settings > Secrets and variables > Actions)

`BUFFER_API_KEY` is required for publishing. `BUFFER_YOUTUBE_CHANNEL_ID` and `BUFFER_TIKTOK_CHANNEL_ID` are optional (the channels are found automatically if they are missing). For the topic scout: `SCICLIPS_GEMINI_API_KEY`, and optionally `GROQ_API_KEY` or the Cloudflare pair. `GITHUB_TOKEN` is supplied by GitHub itself.

A Buffer post being accepted is not the same as the video being public: always check the platform itself.
