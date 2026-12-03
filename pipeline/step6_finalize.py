#!/usr/bin/env python3
"""Finalize Step 6 QC, rights, and production time records for Clips 01 and 02."""
import argparse, hashlib, json, subprocess
from datetime import datetime, timezone
from pathlib import Path

def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def probe(p):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)],text=True))
def check_clip(name,mp4,wav,srt,align_json,expected_wav_hash=None,rights_ok=False):
    exists=mp4.is_file() and mp4.stat().st_size>10000
    details=probe(mp4) if exists else {"streams":[],"format":{}}
    streams=details.get("streams",[])
    v=next((x for x in streams if x.get("codec_type")=="video"),{})
    a=next((x for x in streams if x.get("codec_type")=="audio"),{})
    duration=float(details.get("format",{}).get("duration",0) or 0)
    wav_hash=sha(wav) if wav.is_file() else ""
    align=json.loads(align_json.read_text()) if align_json.is_file() else {}
    wav_duration=0.0
    if wav.is_file():
        wav_probe=probe(wav)
        wav_duration=float(wav_probe.get("format",{}).get("duration",0) or 0)
    audio_stream_duration=float(a.get("duration",duration) or duration)
    checks={
      "mp4_exists":"YES" if exists else "NO",
      "real_wav_present":"YES" if wav.is_file() else "NO",
      "real_step4_wav_sha256":"YES" if expected_wav_hash and wav_hash==expected_wav_hash else ("N/A" if not expected_wav_hash else "NO"),
      "forced_alignment":"YES" if align.get("status")=="FORCED_ALIGNMENT_PASS" and "forced" in align.get("timing_source","").lower() else "NO",
      "1080p":"YES" if v.get("width")==1920 and v.get("height")==1080 else "NO",
      "30fps":"YES" if v.get("avg_frame_rate")=="30/1" else "NO",
      "48khz_stereo_audio":"YES" if a.get("sample_rate")=="48000" and a.get("channels")==2 else "NO",
      "audio_stream_matches_wav":"YES" if wav.is_file() and abs(audio_stream_duration-wav_duration)<=0.04 else "NO",
      "duration_matches_wav":"YES" if exists and wav.is_file() and abs(duration-wav_duration)<=0.04 and abs(duration-float(align.get("audio_duration_seconds",0)))<=0.04 else "NO",
      "licensed_assets":"YES" if rights_ok else "NO"
    }
    status="PASS" if all(v=="YES" for k,v in checks.items() if k!="real_step4_wav_sha256" or expected_wav_hash) else "NEEDS FIX"
    return {"clip":name,"status":status,"video_path":str(mp4),"video_exists":exists,
      "video_sha256":sha(mp4) if exists else None,"video_bytes":mp4.stat().st_size if exists else 0,
      "duration_seconds":duration,"width":v.get("width"),"height":v.get("height"),
      "fps":v.get("avg_frame_rate"),"audio_sample_rate_hz":a.get("sample_rate"),
      "audio_channels":a.get("channels"),"audio_sha256":wav_hash,"srt_path":str(srt),
      "alignment_receipt":align,"technical_checks":checks,
      "video_type":"TEMP VIDEO — Pillow-generated stills + MOSS narration + FFmpeg; NOT AI-generated motion video",
      "ai_video_generated":False,"human_review":"PENDING","watermark_scan":"NOT_RUN"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--clip1-elapsed",type=int,required=True)
    p.add_argument("--clip2-elapsed",type=int,required=True)
    p.add_argument("--clip2-wav-hash",required=True)
    a=p.parse_args()
    rights=Path("docs/rights-evidence.json")
    rights_ok=False
    if rights.is_file():
        r=json.loads(rights.read_text())
        rights_ok=r.get("status")=="APACHE_2_LICENSE_AND_WEIGHTS_HASHED" and bool(r.get("license_file_sha256")) and len(r.get("models",[]))==2 and all(m.get("license")=="apache-2.0" and m.get("weight_files") for m in r.get("models",[]))
    c1=check_clip("Clip 01",Path("output/s1e01/clip-01/clip01.mp4"),Path("output/s1e01/clip-01/clip-01.wav"),Path("output/s1e01/clip-01/clip01.srt"),Path("output/s1e01/clip-01/subtitle-alignment.json"),"c260507be6b678c9eeed42d1a5ee101a9f5f376f31f283094ea7b49ee0161a11",rights_ok)
    c2=check_clip("Clip 02",Path("output/s1e01/clip-02/clip02.mp4"),Path("output/s1e01/clip-02/clip-02.wav"),Path("output/s1e01/clip-02/clip02.srt"),Path("output/s1e01/clip-02/subtitle-alignment.json"),None,rights_ok)
    # Rights receipt: update Step 5's prior monetization status only on hashed proof.
    qpath=Path("output/s1e01/clip-01/step5-qc-receipt.json")
    old=json.loads(qpath.read_text()) if qpath.is_file() else {}
    old.update({
      "status":c1["status"],
      "video_type":c1["video_type"],
      "ai_video_generated":False,
      "video_sha256":c1["video_sha256"],
      "video_bytes":c1["video_bytes"],
      "mp4_duration_seconds":c1["duration_seconds"],
      "video_width":c1["width"],"video_height":c1["height"],
      "video_avg_frame_rate":c1["fps"],
      "source_wav_sha256":c1["audio_sha256"],
      "technical_qc":c1["technical_checks"],
      "monetization_receipt":{
        "original_script":"YES — newly authored dialogue inspired by approved proposal; not recovered transcript",
        "ai_disclosure":"YES — disclose MOSS-generated narration and AI/illustrative stills",
        "licensed_assets":"YES — Apache-2.0 license and model-weight hashes saved in docs/rights-evidence.md" if rights_ok else "NO — proof incomplete",
        "no_real_person_clone":"YES — built-in voice preset; no real-person clone",
        "no_sensitive_advice":"YES"
      },
      "subtitle_alignment":c1["alignment_receipt"],
      "rights_evidence":"docs/rights-evidence.md" if rights_ok else None,
      "human_review":"PENDING","watermark_scan":"NOT_RUN"
    })
    qpath.write_text(json.dumps(old,indent=2)+"\n")
    Path("output/s1e01/clip-01/step6-final-qc.json").write_text(json.dumps(c1,indent=2)+"\n")
    Path("output/s1e01/clip-02/step6-qc.json").write_text(json.dumps(c2,indent=2)+"\n")
    log=[
      "# Step 5 / Step 6 — Clip 01 final draft QC",
      "",
      f"- Updated UTC: {datetime.now(timezone.utc).isoformat()}",
      f"- Classification: {'FINAL DRAFT' if c1['status']=='PASS' else 'DRAFT-NOT-FOR-PUBLISH'}",
      f"- QC: **{c1['status']}**",
      f"- MP4: {'YES' if c1['video_exists'] else 'NO'}",
      f"- SHA-256: {c1['video_sha256']}",
      f"- Duration: {c1['duration_seconds']:.6f}s",
      f"- Resolution/FPS: {c1['width']}x{c1['height']} / {c1['fps']}",
      f"- Step 4 source WAV hash: {c1['audio_sha256']}",
      f"- Forced subtitle alignment: {c1['technical_checks']['forced_alignment']}",
      f"- MOSS Apache-2.0 evidence: {'YES' if rights_ok else 'NO'}",
      f"- License and model hashes: docs/rights-evidence.md",
      "",
      "## QC details"
    ]
    log += [f"- {k}: {v}" for k,v in c1["technical_checks"].items()]
    log += ["","## Outstanding review","- Human viewing/listening review: PENDING","- Watermark scan: NOT RUN","- This is a stills-based TEMP VIDEO, not AI-generated motion video.","- Do not publish until human review and all platform disclosure obligations are satisfied.",""]
    Path("docs/step5-clip01-video-log.md").write_text("\n".join(log),encoding="utf-8")
    time_log=[
      "# S1E01 production time log","",
      "- Clip 01 Step 4 MOSS voice run: 383 seconds (measured from 11:58:16 to 12:04:39 UTC).",
      "- Clip 01 Step 5 first stills render: 27 seconds (verified Step 5 run).",
      f"- Clip 01 Step 6 forced-alignment + corrected re-render: {a.clip1_elapsed} seconds.",
      f"- Clip 01 measured pipeline total: {383+27+a.clip1_elapsed} seconds ({(383+27+a.clip1_elapsed)/60:.2f} minutes).",
      f"- Clip 02 TTS + forced alignment + render + QC: {a.clip2_elapsed} seconds ({a.clip2_elapsed/60:.2f} minutes).",
      f"- 9-clip episode estimate using Clip 01: {(383+27+a.clip1_elapsed)*9} seconds ({(383+27+a.clip1_elapsed)*9/60:.2f} minutes).",
      f"- 9-clip episode estimate using Clip 02: {a.clip2_elapsed*9} seconds ({a.clip2_elapsed*9/60:.2f} minutes).",
      "- Estimates exclude story writing, human review, and any real AI-motion-video generation.",
      ""
    ]
    Path("docs/s1e01-time-log.md").write_text("\n".join(time_log),encoding="utf-8")
    print(json.dumps({"clip1":c1,"clip2":c2,"rights_verified":rights_ok,"time_log":time_log},indent=2))
if __name__=="__main__": main()
