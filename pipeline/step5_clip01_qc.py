#!/usr/bin/env python3
"""Independent technical probe and honest monetization/QC receipt for Clip 01."""
import argparse, hashlib, json, subprocess
from datetime import datetime, timezone
from pathlib import Path

EXPECTED="c260507be6b678c9eeed42d1a5ee101a9f5f376f31f283094ea7b49ee0161a11"
TARGET=136.72
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def probe(p):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)],text=True))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--video",type=Path,required=True)
    ap.add_argument("--audio",type=Path,required=True)
    ap.add_argument("--script",type=Path,required=True)
    ap.add_argument("--receipt",type=Path,required=True)
    ap.add_argument("--elapsed",default="")
    a=ap.parse_args()
    exists=a.video.is_file() and a.video.stat().st_size>10000
    audio_hash=sha(a.audio) if a.audio.exists() else ""
    audio_hash_ok=audio_hash==EXPECTED
    details=probe(a.video) if exists else {"streams":[],"format":{}}
    streams=details.get("streams",[])
    v=next((x for x in streams if x.get("codec_type")=="video"),{})
    au=next((x for x in streams if x.get("codec_type")=="audio"),{})
    fmt=float(details.get("format",{}).get("duration",0) or 0)
    adur=float(au.get("duration",fmt) or fmt)
    checks={
      "video_exists":"YES" if exists else "NO",
      "real_step4_wav_sha256":"YES" if audio_hash_ok else "NO",
      "audio_sync":"YES" if audio_hash_ok and abs(adur-136.72)<=0.04 else "NO",
      "subtitle_sync":"NO — estimated word-weighted timings; forced alignment/audio review not performed",
      "resolution_1080p":"YES" if v.get("width")==1920 and v.get("height")==1080 else "NO",
      "fps_30":"YES" if v.get("avg_frame_rate")=="30/1" else "NO",
      "duration_2m16_72s":"YES" if abs(fmt-TARGET)<=0.04 else "NO",
    }
    flags={
      "original_script":"YES — newly authored Clip 01 dialogue, not a proposal transcript",
      "ai_disclosure":"YES — MOSS-generated narration and generated illustrative stills must be disclosed",
      "licensed_assets":"NO — commercial-use clearance for the MOSS voice/model remains unverified",
      "no_real_person_clone":"YES — no real-person voice clone used",
      "no_sensitive_advice":"YES — no sensitive advice in this dialogue",
    }
    elapsed=int(a.elapsed) if str(a.elapsed).isdigit() else None
    status="PASS" if all(checks[k]=="YES" for k in ("video_exists","real_step4_wav_sha256","audio_sync","resolution_1080p","fps_30","duration_2m16_72s")) and checks["subtitle_sync"]=="YES" and flags["licensed_assets"].startswith("YES") else "NEEDS FIX"
    data={
      "receipt_type":"VELVET_CLIP01_STEP5_TEMP_VIDEO_QC_V1","status":status,
      "timestamp_utc":datetime.now(timezone.utc).isoformat(),
      "video_type":"TEMP VIDEO — Pillow-generated stills + real Step 4 MOSS WAV + burned subtitles + FFmpeg; NOT AI-generated motion video",
      "ai_video_generated":False,"mp4_exists":exists,
      "video_path":str(a.video),"video_sha256":sha(a.video) if exists else None,
      "video_bytes":a.video.stat().st_size if exists else 0,
      "mp4_duration_seconds":fmt,"video_width":v.get("width"),"video_height":v.get("height"),
      "video_avg_frame_rate":v.get("avg_frame_rate"),"video_codec":v.get("codec_name"),
      "audio_codec":au.get("codec_name"),"audio_sample_rate_hz":au.get("sample_rate"),
      "audio_channels":au.get("channels"),"source_wav_sha256":audio_hash,
      "source_wav_sha256_expected":EXPECTED,"time_taken_seconds":elapsed,
      "technical_qc":checks,"monetization_receipt":flags,
      "limitations":["Subtitle timing is provisional and not forced-aligned to the waveform.",
                     "Commercial-use clearance for the MOSS voice/model is not yet verified.",
                     "Stills-only temporary render; no AI-generated motion/video."],
      "human_review":"PENDING","watermark_scan":"NOT_RUN"
    }
    a.receipt.parent.mkdir(parents=True,exist_ok=True)
    a.receipt.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    log=Path("docs/step5-clip01-video-log.md"); log.parent.mkdir(parents=True,exist_ok=True)
    lines=[
      "# Step 5 — Clip 01 temporary video, mix and QC","",
      f"- Generated at (UTC): {data['timestamp_utc']}",
      f"- Video: {'YES' if exists else 'NO'}; SHA-256: {data['video_sha256'] or 'N/A'}",
      f"- Duration: {fmt:.3f}s (target 136.720s)",
      f"- Resolution: {v.get('width')}x{v.get('height')}; FPS: {v.get('avg_frame_rate')}",
      f"- Real Step 4 WAV hash verified: {'YES' if audio_hash_ok else 'NO'} ({audio_hash})",
      f"- Time taken for Clip 01 video render: {elapsed if elapsed is not None else 'NOT_REPORTED'} seconds",
      f"- Overall QC: **{status}**","","## QC"]
    lines += [f"- {k}: {v}" for k,v in checks.items()]
    lines += ["","## Monetization receipt"]+[f"- {k}: {v}" for k,v in flags.items()]
    lines += ["","## Classification","- TEMP VIDEO — stills + real audio. This is NOT real AI-generated motion video.",
              "- Subtitle timings are provisional estimates, not forced alignment; human/audio review remains pending.",
              "- Commercial-use clearance remains unverified. No publishing approval is implied.",""]
    log.write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps(data,indent=2))
    if not exists: raise SystemExit("MP4_NOT_GENERATED")
if __name__=="__main__": main()
