#!/usr/bin/env python3
"""Build a clearly labelled interim S1E01 review draft from the existing slideshow master.

This is deliberately NOT a final/cinematic render. It preserves the existing still-image,
Ken Burns, narration and subtitle content, upscales to 1080p, and burns an explicit draft label.
"""
from __future__ import annotations
import argparse, hashlib, json, shutil, subprocess
from datetime import datetime, timezone
from pathlib import Path

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""): h.update(chunk)
    return h.hexdigest()

def probe(path: Path) -> dict:
    raw=subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],text=True)
    return json.loads(raw)

def main() -> int:
    p=argparse.ArgumentParser()
    p.add_argument("--episode",choices=[f"S1E{n:02d}" for n in range(1,9)],default="S1E01")
    p.add_argument("--input",type=Path)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    a.input=a.input or (Path("output")/a.episode.lower()/"episode.mp4")
    a.output=a.output or (Path("draft-delivery")/a.episode/f"INTERIM-DRAFT-{a.episode}-1080p.mp4")
    if not a.input.is_file():
        print(json.dumps({"status":"BLOCKED","reason":"assembled S1E01 source MP4 does not exist; no draft fabricated"}))
        return 2
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("FFMPEG_OR_FFPROBE_MISSING")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    draw=f"drawtext=fontfile={font}:text='INTERIM DRAFT - STILLS + VOICE SLIDESHOW':fontcolor=white:fontsize=30:box=1:boxcolor=black@0.72:boxborderw=14:x=(w-text_w)/2:y=h-90"
    vf=f"scale=1920:1080:flags=lanczos,setsar=1,{draw}"
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(a.input),
                    "-vf",vf,"-r","30","-c:v","libx264","-preset","veryfast","-crf","20",
                    "-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-ac","2",
                    "-movflags","+faststart",str(a.output)],check=True)
    info=probe(a.output)
    streams=info.get("streams",[])
    v=next((x for x in streams if x.get("codec_type")=="video"),{})
    au=next((x for x in streams if x.get("codec_type")=="audio"),{})
    checks={"video_1920x1080":v.get("width")==1920 and v.get("height")==1080,
            "video_30fps":v.get("avg_frame_rate")=="30/1",
            "audio_48khz_stereo":au.get("sample_rate")=="48000" and au.get("channels")==2,
            "nonempty_mp4":a.output.is_file() and a.output.stat().st_size>10000}
    if not all(checks.values()): raise RuntimeError(f"DRAFT_TECHNICAL_CHECK_FAILED:{checks}")
    receipt={"schema":"VELVET_INTERIM_DRAFT_RECEIPT_V1","status":"DRAFT_READY_FOR_REVIEW",
      "episode":a.episode,"created_at_utc":datetime.now(timezone.utc).isoformat(),
      "output":str(a.output),"sha256":sha(a.output),"source_sha256":sha(a.input),
      "video_type":"STILLS_PLUS_KEN_BURNS_PLUS_VOICE_PLUS_SUBTITLES",
      "genuine_ai_motion_video":False,"resolution":"1920x1080","frame_rate":"30/1",
      "audio":"48kHz stereo","duration_seconds":float(info["format"]["duration"]),
      "technical_checks":checks,"watermark_scan":"NOT_RUN","human_review":"PENDING",
      "final_release_authorized":False,
      "label":"INTERIM DRAFT - STILLS + VOICE SLIDESHOW",
      "warning":"Upscaling does not create genuine AI motion. Not cinematic-final and not approved for YouTube publication."}
    (a.output.parent/"draft-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    (a.output.parent/"README-DRAFT.txt").write_text(
      f"{a.episode} INTERIM REVIEW DRAFT\n"
      "Type: Stills + Ken Burns + voice + subtitles slideshow.\n"
      "1080p30 is an upscale/encode of existing source; it is NOT genuine AI motion footage.\n"
      "Watermark scan: NOT RUN. Human review: PENDING. Final release: BLOCKED pending cinematic gate PASS.\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
