#!/usr/bin/env python3
"""Fail-closed cinematic release gate for Velvet Files.

A 1080p encode of still images is not accepted as AI motion video. This gate
requires verifiable motion-model receipts, per-clip watermark scans and rights,
YouTube AI-disclosure evidence, a 9-clip episode assembly receipt, and final QC.
"""
from __future__ import annotations
import argparse, hashlib, json, shutil, subprocess
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(".")
EXPECTED_CLIPS = 9

def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def probe(path: Path):
    if not shutil.which("ffprobe"):
        return None
    try:
        raw = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format",
             "-of", "json", str(path)], text=True, stderr=subprocess.STDOUT
        )
        return json.loads(raw)
    except Exception:
        return None

def video_stream(info):
    if not info:
        return {}
    return next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})

def audio_stream(info):
    if not info:
        return {}
    return next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), {})

def check_clip(season: int, episode: int, clip: int, rights: dict):
    root = Path(f"output/s{season}e{episode:02d}/clip-{clip:02d}")
    reasons = []
    receipt_path = root / "video-receipt.json"
    if not receipt_path.exists():
        receipt_path = root / "clip-qc-receipt.json"
    receipt = read_json(receipt_path) if receipt_path.exists() else None
    if not receipt:
        return {"clip": clip, "status": "HOLD", "reasons": ["missing readable motion-video receipt"]}

    video_value = receipt.get("output") or receipt.get("video_path") or receipt.get("path")
    video = Path(video_value) if video_value else None
    if video and not video.is_absolute():
        video = ROOT / video
    if not video or not video.is_file():
        reasons.append("receipt output MP4 missing")
        info = None
    else:
        info = probe(video)
        if not info:
            reasons.append("ffprobe could not inspect MP4")
    genuine = (receipt.get("ai_video_generated") is True
               or receipt.get("motion_video_generated") is True)
    kind = str(receipt.get("video_type", "")).upper()
    if not genuine or "AI_GENERATED_MOTION_VIDEO" not in kind:
        reasons.append("not verified as genuine AI-generated motion video (stills/Ken Burns rejected)")
    model = receipt.get("motion_model") or receipt.get("video_model") or {}
    if not (model.get("id") and model.get("revision")):
        reasons.append("motion model ID and immutable revision missing")
    if video and video.is_file():
        expected_sha = receipt.get("sha256") or receipt.get("video_sha256")
        actual_sha = digest(video)
        if not expected_sha or expected_sha != actual_sha:
            reasons.append("video SHA-256 missing or does not match receipt")
        v = video_stream(info)
        if (v.get("width"), v.get("height")) != (1920, 1080):
            reasons.append("final clip is not 1920x1080")
        if v.get("avg_frame_rate") != "30/1":
            reasons.append("final clip is not 30 fps")
        a = audio_stream(info)
        if a and (a.get("sample_rate") != "48000" or a.get("channels") != 2):
            reasons.append("audio is not 48 kHz stereo")
    # A model's license and weight hashes must be represented separately from TTS rights.
    model_id = model.get("id")
    video_models = rights.get("video_models", []) if rights else []
    model_rights = next((m for m in video_models if m.get("id") == model_id), None)
    if not model_rights or not model_rights.get("license") or not model_rights.get("revision") or not model_rights.get("weight_files"):
        reasons.append("video-model license/revision/weight-hash evidence missing")
    asset_rights = read_json(root / "asset-rights.json")
    if not asset_rights or asset_rights.get("status") != "PASS":
        reasons.append("per-clip third-party asset rights receipt missing or not PASS")
    scan = read_json(root / "watermark-scan.json")
    if not scan or scan.get("status") != "PASS":
        reasons.append("per-clip watermark scan missing or not PASS")
    elif not video or scan.get("video_sha256") != digest(video):
        reasons.append("watermark scan is not bound to this exact MP4 SHA-256")
    elif not scan.get("method") or int(scan.get("frames_sampled", 0)) < 1:
        reasons.append("watermark scan method/frame evidence incomplete")
    return {"clip": clip, "status": "PASS" if not reasons else "HOLD",
            "video": str(video) if video else None,
            "video_sha256": digest(video) if video and video.is_file() else None,
            "reasons": reasons}

def check_episode(season: int, episode: int, rights: dict):
    root = Path(f"output/s{season}e{episode:02d}")
    clips = [check_clip(season, episode, c, rights) for c in range(1, EXPECTED_CLIPS + 1)]
    reasons = []
    failed = [c for c in clips if c["status"] != "PASS"]
    if failed:
        reasons.append(f"{len(failed)}/{EXPECTED_CLIPS} clips failed cinematic evidence gate")
    disclosure = read_json(root / "ai-disclosure.json")
    if not disclosure or disclosure.get("status") != "PASS" or disclosure.get("youtube_studio_ai_use") != "YES":
        reasons.append("YouTube AI-use disclosure evidence missing/not confirmed")
    assembly = read_json(root / "assembly-receipt.json")
    episode_mp4 = root / "episode.mp4"
    if not assembly or assembly.get("status") != "PASS":
        reasons.append("episode assembly receipt missing or not PASS")
    elif int(assembly.get("clip_count", 0)) != EXPECTED_CLIPS:
        reasons.append("assembly receipt does not prove all 9 clips were assembled")
    if not episode_mp4.is_file():
        reasons.append("assembled episode.mp4 missing")
        info = None
    else:
        info = probe(episode_mp4)
        if not info:
            reasons.append("ffprobe could not inspect assembled episode")
        v, a = video_stream(info), audio_stream(info)
        if (v.get("width"), v.get("height")) != (1920, 1080):
            reasons.append("episode master is not 1920x1080")
        if v.get("avg_frame_rate") != "30/1":
            reasons.append("episode master is not 30 fps")
        if a and (a.get("sample_rate") != "48000" or a.get("channels") != 2):
            reasons.append("episode audio is not 48 kHz stereo")
        try:
            duration = float(info["format"]["duration"])
            if not 900 <= duration <= 1200:
                reasons.append(f"episode duration {duration:.2f}s is outside 15–20 minutes")
        except Exception:
            reasons.append("episode duration unavailable")
    final_qc = read_json(root / "final-qc.json")
    if not final_qc or final_qc.get("final_qc") != "PASS":
        reasons.append("final-qc.json missing or not PASS")
    elif episode_mp4.is_file() and final_qc.get("sha256") != digest(episode_mp4):
        reasons.append("Final QC SHA-256 does not match assembled episode")
    elif final_qc.get("human_review") != "APPROVED":
        reasons.append("human review not explicitly APPROVED")
    if not rights or not rights.get("video_models"):
        reasons.append("series-level video model rights evidence missing")
    return {"episode": f"S{season}E{episode:02d}",
            "status": "PASS" if not reasons else "HOLD",
            "clip_pass_count": EXPECTED_CLIPS - len(failed),
            "clips": clips, "reasons": reasons}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seasons", nargs="+", type=int, choices=(1, 2, 3), default=[1])
    p.add_argument("--start-episode", type=int, default=1)
    p.add_argument("--end-episode", type=int, default=8)
    p.add_argument("--report", type=Path, default=Path("docs/cinematic-release-gate.json"))
    a = p.parse_args()
    if not (1 <= a.start_episode <= a.end_episode <= 8):
        p.error("episode range must be within 1..8")
    rights = read_json(Path("docs/rights-evidence.json"))
    results = []
    for season in a.seasons:
        for episode in range(a.start_episode, a.end_episode + 1):
            results.append(check_episode(season, episode, rights))
    passed = sum(x["status"] == "PASS" for x in results)
    payload = {
        "schema": "VELVET_CINEMATIC_RELEASE_GATE_V1",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": {"seasons": a.seasons, "episodes_per_season_checked": [a.start_episode, a.end_episode]},
        "required_clip_count_per_episode": EXPECTED_CLIPS,
        "passed_episodes": passed, "held_episodes": len(results) - passed,
        "release_authorized": bool(results) and passed == len(results),
        "episodes": results,
        "policy": "No still-image slideshow, Ken Burns render, unverified watermark scan, or unverified rights/disclosure receipt can pass."
    }
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    raise SystemExit(0 if payload["release_authorized"] else 1)

if __name__ == "__main__":
    main()
