"""Makes the finished videos for one topic: scenes, narration, subtitles, thumbnail and description.

Output goes to output/<topic_id>/<format>_<variant>/final/ (not stored in Git):
  <topic_id>_<format>_<variant>.mp4   the finished video with burned-in subtitles and audio
  <topic_id>_<format>_<variant>.srt   subtitles
  description.txt                     text for the YouTube / TikTok description (real sources are listed here)
  thumbnail.jpg                       cover picture
  final_report.json                   what was checked, and whether the video is fit to publish
Draft quality is smaller and faster; only "full" quality is meant for publishing.
"""
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from animation.two_d import themes  # noqa: E402
from animation.two_d.canvas import use_theme  # noqa: E402
from animation.two_d.renderer import RenderError, frame_rate, frame_size, render_storyboard  # noqa: E402
from animation.two_d.thumbnail import make_thumbnail  # noqa: E402
from audio.pipeline import produce  # noqa: E402
from content.script_generator import ScriptError, available_variants, generate_script  # noqa: E402
from content.storyboard_generator import generate_storyboard  # noqa: E402
from content.topic_manager import load_topic_record  # noqa: E402
from rendering.assembler import AssemblyError, assemble, build_description, concat_clips  # noqa: E402
from rendering.video_validator import validate_final, validate_video  # noqa: E402
from research.science_validator import validate_topic_id  # noqa: E402

VOICE_NAMES = {"kokoro": "Kokoro"}


def _description(record, timed, fmt, provider, profile):
    """build_description with an honest voice line (the voice may be missing)."""
    if provider == "none":
        text = build_description(record, timed, fmt, "none")
        return text.replace("- The narration is a synthetic voice (none).",
                            "- This video has no narration; it uses on-screen subtitles.")
    name = VOICE_NAMES.get(provider, provider)
    if profile:
        name = f"{name}, {profile.replace('_', ' ')} style"
    return build_description(record, timed, fmt, name)


def _make_one(root, record, rendering, science, topic_id, fmt, variant, out_dir, quality, narration, theme_name):
    """Builds one finished video. Returns (ok, lines)."""
    lines = []
    tag = f"{fmt}/{variant}"
    script = generate_script(record, fmt, variant, rendering, science)
    storyboard = generate_storyboard(script, record, rendering)
    base = Path(out_dir) / topic_id / f"{fmt}_{variant}"
    audio = produce(storyboard, record, rendering, base, narration or "none")
    storyboard = audio["storyboard"]
    reports = render_storyboard(storyboard, record, base / "scenes", quality)
    width, height = frame_size(storyboard, quality)
    fps = frame_rate(storyboard, quality)
    max_mb = rendering.get("max_output_size_mb", 200)

    bad_scenes = 0
    for report in reports:
        problems = validate_video(report["path"], width, height, report["duration_seconds"], 0.3, fps,
                                  max_size_mb=max_mb)
        for problem in problems:
            lines.append(f"    scene {report['scene_number']}: {problem}")
        bad_scenes += bool(problems)

    work = base / "work"
    final = base / "final"
    final.mkdir(parents=True, exist_ok=True)
    silent = concat_clips([r["path"] for r in reports], work / "silent.mp4")
    stem = f"{topic_id}_{fmt}_{variant}"
    mp4 = final / f"{stem}.mp4"
    settings = rendering.get("final", {})
    assemble(silent, mp4, audio["files"].get("audio_mix"), audio["files"]["ass"], fps,
             settings.get("crf", 20), settings.get("preset", "medium"), None)
    shutil.copyfile(audio["files"]["srt"], final / f"{stem}.srt")
    make_thumbnail(record, fmt, final / "thumbnail.jpg")

    timed = storyboard
    timeline = audio["timeline"]
    provider = audio["provider"]
    profile = timeline.get("voice_profile")
    (final / "description.txt").write_text(_description(record, timed, fmt, provider, profile), encoding="utf-8")

    checked = validate_final(str(mp4), fmt, width, height, fps, timed["total_duration_seconds"], rendering,
                             quality == "full", bool(audio["files"].get("audio_mix")))
    problems = list(checked["problems"]) + list(audio["problems"])
    if bad_scenes:
        problems.append(f"{bad_scenes} scene clip(s) failed their checks.")
    publishable_voice = provider != "none" and bool(timeline["publishable"])
    final_report = {
        "topic_id": topic_id, "format": fmt, "variant": variant, "quality": quality, "theme": theme_name,
        "video": mp4.name, "resolution": f"{width}x{height}", "fps": fps,
        "duration_seconds": timed["total_duration_seconds"], "voice": provider,
        "voice_profile": profile, "publishable_voice": publishable_voice,
        "loudness_lufs": timeline.get("loudness_lufs"), "problems": problems,
        "warnings": list(checked["warnings"]) + list(audio["notes"]),
    }
    (final / "final_report.json").write_text(json.dumps(final_report, indent=2) + "\n", encoding="utf-8")

    lines.append(f"{tag}: {'OK' if not problems else 'PROBLEMS'} - {mp4.name}, {width}x{height} at {fps} fps, "
                 f"about {timed['total_duration_seconds']:.0f} s ({quality} quality, {theme_name} style)")
    lines.append(f"    narration: {provider if provider != 'none' else 'none (subtitles only)'}, "
                 f"{timeline['subtitle_cues']} subtitle cues"
                 + (f", loudness {timeline['loudness_lufs']:.1f} LUFS" if timeline.get("loudness_lufs") is not None else ""))
    for note in audio["notes"]:
        lines.append(f"    note: {note}")
    for problem in problems:
        lines.append(f"    problem: {problem}")
    if timeline.get("licence_note") and not timeline.get("publishable"):
        lines.append(f"    licence: {timeline['licence_note']}")
    return not problems, lines


def run(root, topic_id, video_format, out_dir, quality="draft", narration=None, variants=None):
    """Returns (ok, report_lines). narration is kokoro or none."""
    try:
        record = load_topic_record(root, topic_id)
    except FileNotFoundError:
        return False, [f"No topic record at topics/records/{topic_id}.json"]
    with open(Path(root) / "config" / "config.json", encoding="utf-8") as handle:
        rendering = json.load(handle)["rendering"]

    theme_name = os.environ.get("THEME_OVERRIDE") or rendering.get("style", {}).get("theme", "classic")
    if theme_name not in themes.THEMES:
        return False, [f"Unknown theme '{theme_name}'. Known themes: {', '.join(themes.THEMES)}"]

    science = validate_topic_id(root, topic_id)
    if science["status"] == "failed":
        return False, ["Science check failed; nothing was made."] + science["errors"]

    lines, ok = [], True
    formats = ["short", "long"] if video_format == "both" else [video_format]
    with use_theme(theme_name):
        for fmt in formats:
            for variant in (variants or available_variants(record)):
                try:
                    done, more = _make_one(root, record, rendering, science, topic_id, fmt, variant, out_dir,
                                           quality, narration, theme_name)
                except (ScriptError, RenderError, AssemblyError) as err:
                    lines.append(f"{fmt}/{variant}: FAILED - {err}")
                    ok = False
                    continue
                lines += more
                ok = ok and done
    return ok, lines


def main():
    topic_id = os.environ.get("TOPIC_ID", "physics-001")
    video_format = os.environ.get("VIDEO_FORMAT", "short")
    quality = os.environ.get("RENDER_QUALITY", "draft")
    with open("config/config.json", encoding="utf-8") as handle:
        configured = json.load(handle)["rendering"].get("narration", {}).get("provider", "none")
    narration = os.environ.get("NARRATION_PROVIDER") or configured
    if video_format not in ("short", "long", "both"):
        print(f"Unknown video format: {video_format}")
        return 1
    ok, lines = run(".", topic_id, video_format, os.environ.get("OUTPUT_DIR", "output"), quality, narration)
    text = "\n".join(lines)
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write("## Finished videos\n\n```\n" + text + "\n```\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
