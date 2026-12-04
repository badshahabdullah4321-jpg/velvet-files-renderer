#!/usr/bin/env python3
"""Verify a finished S1E01 Clip 01 MP4. Requires ffprobe and Python 3 standard library."""
from __future__ import annotations
import argparse, hashlib, json, shutil, subprocess
from pathlib import Path

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    ap.add_argument("--expected-seconds", type=float, default=5.0)
    ap.add_argument("--duration-tolerance", type=float, default=0.05)
    args = ap.parse_args()
    if not args.video.is_file():
        ap.error(f"Video not found: {args.video}")
    if not shutil.which("ffprobe"):
        ap.error("ffprobe is required; install FFmpeg first.")
    cmd = ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
           "-show_entries", "stream=codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,nb_read_frames,duration",
           "-of", "json", str(args.video)]
    p = subprocess.run(cmd, check=True, capture_output=True, text=True)
    data = json.loads(p.stdout)
    stream = data["streams"][0]
    duration = float(stream.get("duration") or data["format"].get("duration") or 0)
    fps_num, fps_den = map(int, stream.get("avg_frame_rate", stream["r_frame_rate"]).split("/"))
    fps = fps_num / fps_den
    frames = int(stream.get("nb_read_frames") or stream.get("nb_frames") or 0)
    checks = {
        "resolution_1920x1080": int(stream["width"]) == 1920 and int(stream["height"]) == 1080,
        "fps_30": abs(fps - 30.0) < 0.01,
        "duration_5s": abs(duration - args.expected_seconds) <= args.duration_tolerance,
        "exactly_150_frames": frames == 150,
        "file_nonempty": args.video.stat().st_size > 10_000,
    }
    report = {
        "file": str(args.video),
        "sha256": sha256(args.video),
        "bytes": args.video.stat().st_size,
        "video": {"codec": stream.get("codec_name"), "width": stream.get("width"),
                  "height": stream.get("height"), "fps": fps, "duration_seconds": duration,
                  "frame_count": frames},
        "checks": checks,
        "technical_qc": "PASS" if all(checks.values()) else "FAIL",
        "watermark_scan": "MANUAL REVIEW REQUIRED",
        "motion_quality_review": "MANUAL REVIEW REQUIRED",
        "commercial_rights_review": "SEPARATE GATE REQUIRED",
        "youtube_publish": "BLOCKED_PENDING_USER_APPROVAL",
    }
    print(json.dumps(report, indent=2))
    return 0 if all(checks.values()) else 2

if __name__ == "__main__":
    raise SystemExit(main())
