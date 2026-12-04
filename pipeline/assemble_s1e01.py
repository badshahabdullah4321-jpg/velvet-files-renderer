#!/usr/bin/env python3
"""Assemble nine verified genuine-motion clips into the S1E01 1080p episode master.

This stage never generates visuals or invents missing footage. Every input clip
must already have a genuine AI-motion receipt, a separately verified 48 kHz
stereo voice WAV, and WhisperX forced-alignment subtitles. Still-image/Ken
Burns receipts are rejected. Technical assembly PASS is not final release PASS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

CLIP_COUNT = 9
MIN_DURATION = 900.0
MAX_DURATION = 1200.0
WIDTH, HEIGHT, FPS = 1920, 1080, 30
TIME_RE = re.compile(r"^(\d{2,}):(\d{2}):(\d{2}),(\d{3})$")
ROOT = Path(__file__).resolve().parents[1]


class AssemblyError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(command: list[str]) -> str:
    try:
        result = subprocess.run(command, check=True, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return result.stdout
    except subprocess.CalledProcessError as exc:
        tail = (exc.stderr or "")[-3000:]
        raise AssemblyError(f"COMMAND_FAILED:{Path(command[0]).name}:{tail}") from None


def probe(path: Path, ffprobe: str) -> dict:
    raw = run([ffprobe, "-v", "error", "-show_streams", "-show_format",
               "-of", "json", str(path)])
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        raise AssemblyError(f"INVALID_FFPROBE_JSON:{path}") from None


def stream(info: dict, kind: str) -> dict:
    return next((item for item in info.get("streams", [])
                 if item.get("codec_type") == kind), {})


def parse_timestamp(value: str) -> float:
    match = TIME_RE.match(value.strip())
    if not match:
        raise AssemblyError(f"INVALID_SRT_TIMESTAMP:{value}")
    hours, minutes, seconds, millis = map(int, match.groups())
    if minutes >= 60 or seconds >= 60:
        raise AssemblyError(f"INVALID_SRT_TIMESTAMP:{value}")
    return hours * 3600 + minutes * 60 + seconds + millis / 1000


def format_timestamp(value: float) -> str:
    millis = max(0, round(value * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    seconds, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def parse_srt(text: str) -> list[tuple[float, float, str]]:
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip()):
        if not block.strip():
            continue
        lines = block.splitlines()
        timing_index = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing_index is None:
            raise AssemblyError("SRT_CUE_WITHOUT_TIMING_LINE")
        parts = lines[timing_index].split("-->")
        if len(parts) != 2:
            raise AssemblyError("INVALID_SRT_TIMING_LINE")
        start, end = parse_timestamp(parts[0]), parse_timestamp(parts[1])
        body = "\n".join(lines[timing_index + 1:]).strip()
        if end <= start or not body:
            raise AssemblyError("INVALID_SRT_CUE_RANGE_OR_EMPTY_TEXT")
        cues.append((start, end, body))
    if not cues:
        raise AssemblyError("NO_SUBTITLE_CUES")
    return cues


def offset_srt(cues: list[tuple[float, float, str]], offset: float,
               clip_duration: float) -> list[str]:
    rendered = []
    for index, (start, end, body) in enumerate(cues, 1):
        if start < 0 or end > clip_duration + 0.25:
            raise AssemblyError(
                f"SUBTITLE_OUTSIDE_CLIP:{start:.3f}-{end:.3f}:{clip_duration:.3f}")
        rendered.append(
            f"{index}\n{format_timestamp(offset + start)} --> "
            f"{format_timestamp(offset + end)}\n{body}")
    return rendered


def load_json(path: Path, label: str) -> dict:
    if not path.is_file():
        raise AssemblyError(f"MISSING_{label}:{path}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise AssemblyError(f"INVALID_{label}:{path}:{type(exc).__name__}") from None
    if not isinstance(value, dict):
        raise AssemblyError(f"INVALID_{label}_ROOT:{path}")
    return value


def validate_clip(root: Path, number: int, ffprobe: str) -> dict:
    folder = root / f"clip-{number:02d}"
    motion = folder / "motion.mp4"
    voice = folder / "voice.wav"
    captions = folder / "captions.srt"
    video_receipt = load_json(folder / "video-receipt.json", "VIDEO_RECEIPT")
    audio_receipt = load_json(folder / "audio-receipt.json", "AUDIO_RECEIPT")
    alignment = load_json(folder / "captions.alignment.json", "SUBTITLE_ALIGNMENT")

    if not motion.is_file() or motion.stat().st_size < 10_000:
        raise AssemblyError(f"MOTION_MP4_MISSING_OR_EMPTY:clip-{number:02d}")
    if not voice.is_file() or voice.stat().st_size < 1_000:
        raise AssemblyError(f"VOICE_WAV_MISSING_OR_EMPTY:clip-{number:02d}")
    if not captions.is_file():
        raise AssemblyError(f"CAPTIONS_SRT_MISSING:clip-{number:02d}")

    video_type = str(video_receipt.get("video_type", "")).upper()
    model = video_receipt.get("motion_model") or video_receipt.get("video_model") or {}
    if video_receipt.get("ai_video_generated") is not True:
        raise AssemblyError(f"NOT_GENUINE_AI_MOTION:clip-{number:02d}")
    if "AI_GENERATED_MOTION_VIDEO" not in video_type:
        raise AssemblyError(f"INVALID_MOTION_VIDEO_TYPE:clip-{number:02d}")
    if not model.get("id") or not model.get("revision"):
        raise AssemblyError(f"MOTION_MODEL_ID_OR_REVISION_MISSING:clip-{number:02d}")
    recorded_video_hash = video_receipt.get("sha256") or video_receipt.get("video_sha256")
    if not recorded_video_hash or recorded_video_hash != sha256(motion):
        raise AssemblyError(f"MOTION_VIDEO_SHA_MISMATCH:clip-{number:02d}")
    recorded_output = video_receipt.get("output") or video_receipt.get("video_path")
    if recorded_output:
        expected = Path(recorded_output)
        if not expected.is_absolute():
            expected = (ROOT / expected).resolve()
        if expected != motion.resolve():
            raise AssemblyError(f"MOTION_RECEIPT_PATH_MISMATCH:clip-{number:02d}")

    audio_status = str(audio_receipt.get("status", ""))
    if audio_status not in ("REAL_WAV_VERIFIED", "PASS", "AUDIO_QC_PASS"):
        raise AssemblyError(f"AUDIO_RECEIPT_NOT_PASS:clip-{number:02d}:{audio_status}")
    if audio_receipt.get("sha256") != sha256(voice):
        raise AssemblyError(f"VOICE_WAV_SHA_MISMATCH:clip-{number:02d}")
    if int(audio_receipt.get("sample_rate_hz", 0)) != 48000:
        raise AssemblyError(f"VOICE_NOT_48KHZ:clip-{number:02d}")
    if int(audio_receipt.get("channels", 0)) != 2:
        raise AssemblyError(f"VOICE_NOT_STEREO:clip-{number:02d}")

    align_status = str(alignment.get("status", "")).upper()
    if "FORCED_ALIGNMENT_PASS" not in align_status:
        raise AssemblyError(f"SUBTITLE_FORCED_ALIGNMENT_NOT_PASS:clip-{number:02d}")
    if int(alignment.get("subtitle_cues", 0)) < 1 and int(alignment.get("aligned_word_count", 0)) < 1:
        raise AssemblyError(f"SUBTITLE_ALIGNMENT_HAS_NO_CUES_OR_WORDS:clip-{number:02d}")

    video_info = probe(motion, ffprobe)
    audio_info = probe(voice, ffprobe)
    video_stream = stream(video_info, "video")
    audio_stream = stream(audio_info, "audio")
    if not video_stream:
        raise AssemblyError(f"MOTION_VIDEO_STREAM_MISSING:clip-{number:02d}")
    if not audio_stream:
        raise AssemblyError(f"VOICE_AUDIO_STREAM_MISSING:clip-{number:02d}")
    video_duration = float(video_info.get("format", {}).get("duration", 0))
    audio_duration = float(audio_info.get("format", {}).get("duration", 0))
    if video_duration <= 0 or audio_duration <= 0:
        raise AssemblyError(f"INVALID_CLIP_DURATION:clip-{number:02d}")
    if video_duration < audio_duration - 0.1 or video_duration > audio_duration + 1.0:
        raise AssemblyError(
            f"VIDEO_AUDIO_DURATION_MISMATCH:clip-{number:02d}:"
            f"{video_duration:.3f}:{audio_duration:.3f}")

    cues = parse_srt(captions.read_text(encoding="utf-8"))
    if cues[-1][1] > audio_duration + 0.25:
        raise AssemblyError(f"SUBTITLE_EXCEEDS_AUDIO:clip-{number:02d}")
    return {
        "number": number, "folder": folder, "motion": motion, "voice": voice,
        "captions": captions, "duration": audio_duration, "cues": cues,
        "motion_sha256": sha256(motion), "voice_sha256": sha256(voice),
        "subtitle_sha256": sha256(captions), "model": model,
        "video_info": video_info, "audio_info": audio_info,
    }


def assemble(root: Path, output: Path, ffmpeg: str, ffprobe: str,
             min_duration: float, max_duration: float, force: bool) -> dict:
    if not shutil.which(ffmpeg) and not Path(ffmpeg).is_file():
        raise AssemblyError(f"FFMPEG_NOT_FOUND:{ffmpeg}")
    if not shutil.which(ffprobe) and not Path(ffprobe).is_file():
        raise AssemblyError(f"FFPROBE_NOT_FOUND:{ffprobe}")
    if output.exists() and not force:
        raise AssemblyError(f"OUTPUT_EXISTS_USE_FORCE_TO_REPLACE:{output}")

    clips = [validate_clip(root, i, ffprobe) for i in range(1, CLIP_COUNT + 1)]
    total_duration = sum(item["duration"] for item in clips)
    if not min_duration <= total_duration <= max_duration:
        raise AssemblyError(
            f"EPISODE_DURATION_OUT_OF_RANGE:{total_duration:.3f}:"
            f"required_{min_duration:.0f}-{max_duration:.0f}_seconds")

    output.parent.mkdir(parents=True, exist_ok=True)
    subtitle_path = output.with_suffix(".srt")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="s1e01-assembly-") as temp_dir:
        temp = Path(temp_dir)
        normalized = []
        subtitle_blocks = []
        offset = 0.0
        for clip in clips:
            number = clip["number"]
            segment = temp / f"clip-{number:02d}.mp4"
            duration = clip["duration"]
            vf = (f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
                  f"crop={WIDTH}:{HEIGHT},fps={FPS},setsar=1,format=yuv420p")
            af = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
            run([
                ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(clip["motion"]), "-i", str(clip["voice"]),
                "-map", "0:v:0", "-map", "1:a:0", "-vf", vf, "-af", af,
                "-t", f"{duration:.6f}", "-c:v", "libx264", "-preset", "medium",
                "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                "-movflags", "+faststart", str(segment)
            ])
            normalized.append(segment)
            subtitle_blocks.extend(offset_srt(clip["cues"], offset, duration))
            offset += duration

        concat_list = temp / "concat.txt"
        concat_list.write_text(
            "".join("file '" + str(path).replace("'", "'\\''") + "'\n"
                    for path in normalized), encoding="utf-8")
        silent_subtitled = temp / "joined.mp4"
        run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
             "-f", "concat", "-safe", "0", "-i", str(concat_list),
             "-c", "copy", str(silent_subtitled)])
        subtitle_path.write_text("\n\n".join(
            re.sub(r"^\d+$", str(index + 1), block, count=1, flags=re.M)
            for index, block in enumerate(subtitle_blocks)) + "\n",
            encoding="utf-8")
        run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
             "-i", str(silent_subtitled), "-i", str(subtitle_path),
             "-map", "0:v:0", "-map", "0:a:0", "-map", "1:0",
             "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
             "-movflags", "+faststart", str(output)])

    info = probe(output, ffprobe)
    v, a, s = stream(info, "video"), stream(info, "audio"), stream(info, "subtitle")
    duration = float(info.get("format", {}).get("duration", 0))
    checks = {
        "nine_genuine_motion_clips": len(clips) == CLIP_COUNT,
        "h264_video": v.get("codec_name") == "h264",
        "1920x1080": (v.get("width"), v.get("height")) == (WIDTH, HEIGHT),
        "30_fps": v.get("avg_frame_rate") == "30/1",
        "aac_audio": a.get("codec_name") == "aac",
        "48khz_stereo": a.get("sample_rate") == "48000" and a.get("channels") == 2,
        "embedded_subtitles": s.get("codec_name") == "mov_text",
        "duration_15_to_20_minutes": min_duration <= duration <= max_duration,
        "external_srt_exists": subtitle_path.is_file() and subtitle_path.stat().st_size > 0,
    }
    if not all(checks.values()):
        raise AssemblyError("FINAL_ASSEMBLY_TECHNICAL_QC_FAILED:" +
                            json.dumps(checks, sort_keys=True))

    receipt = {
        "receipt_type": "VELVET_S1E01_GENUINE_MOTION_EPISODE_ASSEMBLY_V1",
        "status": "PASS",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "episode": "S1E01",
        "clip_count": len(clips),
        "clips": [{
            "clip": item["number"],
            "motion_path": str(item["motion"]),
            "motion_sha256": item["motion_sha256"],
            "voice_path": str(item["voice"]),
            "voice_sha256": item["voice_sha256"],
            "subtitle_path": str(item["captions"]),
            "subtitle_sha256": item["subtitle_sha256"],
            "duration_seconds": round(item["duration"], 3),
            "motion_model": item["model"],
        } for item in clips],
        "episode_mp4": str(output),
        "episode_srt": str(subtitle_path),
        "sha256": sha256(output),
        "bytes": output.stat().st_size,
        "duration_seconds": round(duration, 3),
        "resolution": f"{WIDTH}x{HEIGHT}",
        "fps": FPS,
        "video_codec": v.get("codec_name"),
        "audio_codec": a.get("codec_name"),
        "audio_sample_rate_hz": int(a.get("sample_rate", 0)),
        "audio_channels": int(a.get("channels", 0)),
        "subtitle_codec": s.get("codec_name"),
        "technical_checks": checks,
        "watermark_scan": "PENDING_SEPARATE_GATE",
        "commercial_rights": "PENDING_SEPARATE_GATE",
        "human_review": "PENDING",
        "final_qc": "HOLD_PENDING_HUMAN_AND_RIGHTS_REVIEW",
        "youtube_publish": "BLOCKED_PENDING_USER_APPROVAL",
    }
    (root / "assembly-receipt.json").write_text(
        json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "output/s1e01")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    parser.add_argument("--min-duration", type=float, default=MIN_DURATION)
    parser.add_argument("--max-duration", type=float, default=MAX_DURATION)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    output = (args.output or root / "episode.mp4").resolve()
    try:
        receipt = assemble(root, output, args.ffmpeg, args.ffprobe,
                           args.min_duration, args.max_duration, args.force)
    except AssemblyError as exc:
        print(f"ASSEMBLY_HOLD:{exc}", file=sys.stderr)
        return 2
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
