#!/usr/bin/env python3
"""Run Clip 01 TTS + temporary stills/audio render and record real elapsed time."""
from __future__ import annotations
import argparse,hashlib,json,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for c in iter(lambda:f.read(1024*1024),b""):h.update(c)
 return h.hexdigest()
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--text",required=True);p.add_argument("--voice",default="Adam")
 p.add_argument("--audio",type=Path,default=Path("output/s1e01/clip01.wav"))
 p.add_argument("--video",type=Path,default=Path("output/s1e01/clip01.mp4"))
 p.add_argument("--stills",type=Path,default=Path("output/s1e01/clip01-stills"))
 p.add_argument("--duration",type=float,default=10.0)
 a=p.parse_args()
 log=Path("docs/s1e01-time-log.md"); log.parent.mkdir(parents=True,exist_ok=True)
 receipt=Path("output/s1e01/clip01-production-receipt.json");receipt.parent.mkdir(parents=True,exist_ok=True)
 start=datetime.now(timezone.utc); t0=time.monotonic(); outcome="FAILED"; error=None
 tts_receipt=Path("output/s1e01/clip01-tts-receipt.json")
 video_receipt=Path("output/s1e01/clip01-video-receipt.json")
 try:
  subprocess.run([sys.executable,"pipeline/tts_moss.py","--text",a.text,"--output",str(a.audio),
    "--voice",a.voice,"--receipt",str(tts_receipt)],check=True)
  subprocess.run([sys.executable,"pipeline/video_gen.py","--audio",str(a.audio),"--output",str(a.video),
    "--text",a.text,"--stills-dir",str(a.stills),"--duration",str(a.duration),"--receipt",str(video_receipt)],check=True)
  outcome="TEMP_VIDEO_RENDERED"
 except Exception as exc:
  error=f"{type(exc).__name__}: {exc}"
 elapsed=round(time.monotonic()-t0,3); end=datetime.now(timezone.utc)
 media={}
 for label,path in (("wav",a.audio),("mp4",a.video)):
  if path.is_file(): media[label]={"path":str(path),"bytes":path.stat().st_size,"sha256":sha(path)}
 receipt_data={"receipt_type":"VELVET_CLIP01_PRODUCTION_RUN_V1","status":outcome,
  "started_utc":start.isoformat(),"finished_utc":end.isoformat(),"elapsed_seconds":elapsed,
  "elapsed_minutes":round(elapsed/60,3),"episode_time_estimate_minutes_x9":round(elapsed/60*9,3) if outcome=="TEMP_VIDEO_RENDERED" else None,
  "voice_preset":a.voice,"dialogue":a.text,"media":media,"error":error,
  "video_classification":"TEMP VIDEO - stills + audio" if outcome=="TEMP_VIDEO_RENDERED" else "NOT_RENDERED",
  "ai_video_generated":False,"watermark_scan":"NOT_RUN","human_review":"PENDING",
  "monetization_status":"NOT_ASSESSED"}
 receipt.write_text(json.dumps(receipt_data,indent=2)+"\n",encoding="utf-8")
 if outcome=="TEMP_VIDEO_RENDERED":
  body=f"""# S1E01 production time log

**Clip 01 status:** TEMP VIDEO — stills + MOSS audio + subtitles; NOT AI-generated video.
**Clip 01 elapsed production time:** {elapsed/60:.3f} minutes ({elapsed:.3f} seconds).
**Episode production estimate:** {elapsed/60*9:.3f} minutes (Clip 01 elapsed × 9), formula recorded as requested. **Caution:** this Clip 01 run is a 10-second technical pilot, not the planned 2-minute segment; the ×9 result is not a valid 15–20-minute episode production forecast.
**Clip 01 MP4 SHA-256:** {media['mp4']['sha256']}
**Clip 01 WAV SHA-256:** {media['wav']['sha256']}
**Run started (UTC):** {start.isoformat()}
**Run finished (UTC):** {end.isoformat()}

This is an actual end-to-end TTS + stills/subtitles/FFmpeg attempt. It is not a full AI-video clip. Watermark scan and human review remain pending. Monetization status is NOT ASSESSED.
"""
 else:
  body=f"""# S1E01 production time log

**Clip 01 status:** DRAFT-NEEDS-FIX — media pipeline did not complete.
**Attempt elapsed:** {elapsed/60:.3f} minutes ({elapsed:.3f} seconds).
**Successful Clip 01 production time:** NOT MEASURED.
**Episode estimate (Clip 1 × 9):** UNKNOWN until a complete clip exists.
**Started (UTC):** {start.isoformat()}
**Finished (UTC):** {end.isoformat()}
**Failure:** {error}
"""
 log.write_text(body,encoding="utf-8")
 print(json.dumps(receipt_data,indent=2))
 return 0 if outcome=="TEMP_VIDEO_RENDERED" else 2
if __name__=="__main__":raise SystemExit(main())
