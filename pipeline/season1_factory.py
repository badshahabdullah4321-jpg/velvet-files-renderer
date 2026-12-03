#!/usr/bin/env python3
"""Sequential Season 1 factory line with fail-closed clip and episode gates.

Important: the current visual generator creates illustrative stills, not AI motion
video. Clips and episodes are explicitly marked TEMP_STILLS and final QC remains
HOLD until genuine licensed motion footage and a watermark scan are supplied.
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, shutil, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageStat

ROOT = Path(".")
REPORT = Path("docs/season1-factory-line-report.md")
LOCKED = ("X-14", "R-7", "H-06", "Peter Hales")
EPISODES = range(1, 9)
CLIPS = range(1, 10)

def run(cmd, *, capture=False):
    return subprocess.run([str(x) for x in cmd], check=True, text=True,
                          stdout=subprocess.PIPE if capture else None,
                          stderr=subprocess.PIPE if capture else None)

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""): h.update(chunk)
    return h.hexdigest()

def probe(path):
    return json.loads(run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",path],capture=True).stdout)

def stamp(sec):
    ms=max(0,round(float(sec)*1000))
    h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def spoken_turns(path):
    raw=Path(path).read_text(encoding="utf-8")
    if "## Dialogue" in raw:
        raw=raw.split("## Dialogue",1)[1]
        if "## Production constraints" in raw:
            raw=raw.split("## Production constraints",1)[0]
    turns=[]
    excluded={"status","draft type","target duration","spoken dialogue word count",
              "scene","cast","scene beat","draft scope","production constraints"}
    for line in raw.splitlines():
        m=re.match(r"^\*\*([^*]+):\*\*\s*(.+?)\s*$",line.strip())
        if not m: continue
        speaker,text=m.group(1).strip(),m.group(2).strip()
        if speaker.lower() in excluded or not text: continue
        turns.append((speaker,text))
    if not turns: raise RuntimeError("NO_SPOKEN_DIALOGUE_LINES")
    return turns

def word_count(turns):
    return sum(len(re.findall(r"\b[\w’'-]+\b", text)) for _,text in turns)

def write_alignment_source(turns, out):
    lines=["# Factory alignment source","","## Dialogue",""]
    lines += [f"**{speaker}:** {text}" for speaker,text in turns]
    lines += ["","## Production constraints","","Use the authored dialogue exactly; do not add words.",""]
    Path(out).write_text("\n".join(lines),encoding="utf-8")

def check_rights():
    p=Path("docs/rights-evidence.json")
    if not p.is_file(): return False
    r=json.loads(p.read_text())
    return (r.get("status")=="APACHE_2_LICENSE_AND_WEIGHTS_HASHED"
            and bool(r.get("license_file_sha256"))
            and len(r.get("models",[]))==2
            and all(m.get("license")=="apache-2.0" and m.get("weight_files") for m in r["models"]))

def edge_score(path):
    im=Image.open(path).convert("L").filter(ImageFilter.FIND_EDGES).resize((320,180))
    return round(ImageStat.Stat(im).var[0],3)

def render(stills, audio, srt, output, width, height, enhance=False):
    wav_info=probe(audio)
    duration=float(wav_info["format"]["duration"])
    images=sorted(Path(stills).glob("shot*.jpg"))
    if len(images)!=8: raise RuntimeError(f"EXPECTED_8_STILLS_FOUND_{len(images)}")
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    import tempfile
    with tempfile.TemporaryDirectory(prefix="velvet-factory-") as td:
        listing=Path(td)/"concat.txt"
        seg=duration/len(images)
        rows=[]
        for img in images:
            rows += ["file '"+str(img.resolve())+"'",f"duration {seg:.6f}"]
        rows += ["file '"+str(images[-1].resolve())+"'"]
        listing.write_text("\n".join(rows)+"\n")
        subtitle=str(Path(srt).resolve()).replace("\\","\\\\").replace(":","\\:")
        vf=f"fps=30,scale={width}:{height}:flags=lanczos,setsar=1,subtitles='{subtitle}':force_style='FontName=DejaVu Sans,FontSize=26,Outline=2,Shadow=1,Alignment=2,MarginV=48'"
        if enhance:
            vf += ",unsharp=5:5:0.8:5:5:0.0,hqdn3d=1.5:1.5:6:6,eq=brightness=0.02:contrast=1.08:saturation=1.12"
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",listing,
             "-i",audio,"-vf",vf,"-af",f"aresample=48000,apad,atrim=duration={duration:.4f}",
             "-t",f"{duration:.4f}","-r","30","-c:v","libx264","-preset","veryfast","-crf","20",
             "-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-ac","2",
             "-movflags","+faststart",output])
    return probe(output)

def validate_video(path, wav, srt, expected_size):
    if not Path(path).is_file() or Path(path).stat().st_size < 10000:
        raise RuntimeError("MP4_MISSING_OR_TOO_SMALL")
    meta=probe(path); streams=meta.get("streams",[])
    v=next((x for x in streams if x.get("codec_type")=="video"),{})
    a=next((x for x in streams if x.get("codec_type")=="audio"),{})
    dur=float(meta["format"]["duration"])
    wavdur=float(probe(wav)["format"]["duration"])
    checks={
      "resolution":(v.get("width"),v.get("height"))==expected_size,
      "fps":v.get("avg_frame_rate")=="30/1",
      "audio_48khz_stereo":a.get("sample_rate")=="48000" and a.get("channels")==2,
      "audio_sync":abs(dur-wavdur)<=0.08,
      "subtitle_file":Path(srt).is_file() and Path(srt).stat().st_size>0,
    }
    if not all(checks.values()): raise RuntimeError("CLIP_TECHNICAL_QC_FAILED:"+json.dumps(checks))
    return {"path":str(path),"checks":checks,"duration_seconds":dur,"sha256":sha(path),"bytes":Path(path).stat().st_size}

def process_clip(ep, clip, rights_ok, moss_cmd, align_python):
    source=Path(f"scripts/s1e{ep:02d}/clip-{clip:02d}-dialogue.txt")
    if not source.is_file(): raise RuntimeError(f"SOURCE_DIALOGUE_MISSING:{source}")
    turns=spoken_turns(source); count=word_count(turns)
    if not 250 <= count <= 300:
        raise RuntimeError(f"DIALOGUE_WORD_COUNT_OUT_OF_RANGE:{count}:expected_250_300")
    if not rights_ok: raise RuntimeError("MOSS_APACHE2_RIGHTS_EVIDENCE_MISSING_OR_INVALID")
    out=Path(f"output/s1e{ep:02d}/clip-{clip:02d}")
    out.mkdir(parents=True,exist_ok=True)
    alignment_source=out/"alignment-source.md"
    write_alignment_source(turns,alignment_source)
    dialogue=out/"dialogue.txt"
    dialogue.write_text("\n".join(t for _,t in turns)+"\n",encoding="utf-8")
    wav=out/f"clip-{clip:02d}.wav"
    receipt=out/"moss-tts-receipt.json"
    run(moss_cmd+["--text",dialogue.read_text(),"--output",wav,"--receipt",receipt,
                  "--voice",os.environ.get("MOSS_TTS_VOICE","Junhao"),"--model-dir","models"])
    mixed=out/f"clip-{clip:02d}-mixed.wav"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",wav,"-af",
         "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000","-ar","48000","-ac","2",mixed])
    align=out/"subtitle-alignment.json"; srt=out/f"clip-{clip:02d}-aligned.srt"
    run([align_python,"pipeline/whisperx_forced_align.py","--audio",mixed,"--script",alignment_source,
         "--output",srt,"--receipt",align])
    alignment=json.loads(align.read_text())
    if alignment.get("status")!="FORCED_ALIGNMENT_PASS":
        raise RuntimeError("WHISPERX_FORCED_ALIGNMENT_NOT_PASS")
    from pipeline.video_gen import make_stills
    raw=out/"stills-before"
    make_stills(raw)
    before=out/f"clip-{clip:02d}-720p-before-enhance.mp4"
    render(raw,mixed,srt,before,1280,720,False)
    before_qc=validate_video(before,mixed,srt,(1280,720))
    enhanced=out/"stills-enhanced"; enhanced.mkdir(exist_ok=True)
    for img in sorted(raw.glob("shot*.jpg")):
        im=Image.open(img).convert("RGB")
        im=ImageEnhance.Sharpness(im).enhance(1.25)
        im=ImageEnhance.Contrast(im).enhance(1.07)
        im=ImageEnhance.Color(im).enhance(1.08)
        im.save(enhanced/img.name,quality=94,optimize=True)
    after=out/f"clip-{clip:02}-1080p-enhanced.mp4"
    render(enhanced,mixed,srt,after,1920,1080,True)
    after_qc=validate_video(after,mixed,srt,(1920,1080))
    comparison={
      "status":"TECHNICAL_ENHANCEMENT_PASS",
      "pillow":["sharpness 1.25x","contrast 1.07x","colour 1.08x"],
      "ffmpeg":["unsharp=5:5:0.8:5:5:0.0","hqdn3d=1.5:1.5:6:6","eq=brightness=0.02:contrast=1.08:saturation=1.12"],
      "before":{"path":str(before),"sha256":before_qc["sha256"],"bytes":before_qc["bytes"],
                "resolution":"1280x720","edge_score":edge_score(next(raw.glob("shot*.jpg")))},
      "after":{"path":str(after),"sha256":after_qc["sha256"],"bytes":after_qc["bytes"],
               "resolution":"1920x1080","edge_score":edge_score(next(enhanced.glob("shot*.jpg")))},
      "duration_seconds":after_qc["duration_seconds"]
    }
    (out/"enhancement-comparison.json").write_text(json.dumps(comparison,indent=2)+"\n")
    receipt_data={
      "status":"CLIP_TECHNICAL_QC_PASS_TEMP_STILLS",
      "episode":f"S1E{ep:02d}","clip":clip,"source_dialogue":str(source),
      "spoken_word_count":count,"locked_reference_check":{k:(k in source.read_text()) for k in LOCKED},
      "tts_receipt":str(receipt),"wav_sha256":sha(wav),"mixed_wav_sha256":sha(mixed),
      "forced_alignment_receipt":str(align),"srt":str(srt),
      "before_qc":before_qc,"after_qc":after_qc,"enhancement_comparison":str(out/"enhancement-comparison.json"),
      "visual_source_type":"TEMP_ILLUSTRATIVE_STILLS_NOT_AI_MOTION_VIDEO",
      "human_review":"PENDING","watermark_scan":"NOT_VERIFIED"
    }
    (out/"clip-qc-receipt.json").write_text(json.dumps(receipt_data,indent=2)+"\n")
    return receipt_data

def shift_srt(path, offset):
    text=Path(path).read_text(encoding="utf-8")
    def sub(m): return stamp((int(m.group(1))*3600+int(m.group(2))*60+int(m.group(3))+int(m.group(4))/1000)+offset)
    return re.sub(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})",sub,text)

def assemble_episode(ep, clip_receipts, rights_ok):
    out=Path(f"output/s1e{ep:02d}")
    mp4s=[Path(r["after_qc"]["path"]) for r in clip_receipts]
    if len(mp4s)!=9 or not all(p.is_file() for p in mp4s):
        raise RuntimeError("EPISODE_ASSEMBLY_REQUIRES_9_ENHANCED_CLIPS")
    import tempfile
    with tempfile.TemporaryDirectory(prefix="velvet-episode-") as td:
        listing=Path(td)/"clips.txt"
        listing.write_text("\n".join("file '"+str(p.resolve())+"'" for p in mp4s)+"\n")
        episode=out/"episode.mp4"
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",listing,
             "-c","copy","-movflags","+faststart",episode])
    ep_srt=[]; offset=0.0
    for r in clip_receipts:
        p=Path(r["srt"]); ep_srt.append(shift_srt(p,offset))
        offset+=float(r["after_qc"]["duration_seconds"])
    (out/"episode.srt").write_text("\n".join(ep_srt),encoding="utf-8")
    meta=probe(episode); streams=meta.get("streams",[])
    v=next((x for x in streams if x.get("codec_type")=="video"),{})
    a=next((x for x in streams if x.get("codec_type")=="audio"),{})
    technical={
      "mp4_exists":episode.is_file() and episode.stat().st_size>10000,
      "1080p":(v.get("width"),v.get("height"))==(1920,1080),
      "30fps":v.get("avg_frame_rate")=="30/1",
      "audio_48khz_stereo":a.get("sample_rate")=="48000" and a.get("channels")==2,
      "episode_subtitles":(out/"episode.srt").is_file() and (out/"episode.srt").stat().st_size>0,
      "apache2_moss_evidence":rights_ok,
      "automated_watermark_scan":"NOT_VERIFIED",
      "genuine_ai_motion_video":"NO — source generator is illustrative stills"
    }
    # Fail closed: no final PASS while watermark scan and genuine footage are missing.
    final_pass=all([technical["mp4_exists"],technical["1080p"],technical["30fps"],
                    technical["audio_48khz_stereo"],technical["episode_subtitles"],
                    technical["apache2_moss_evidence"]]) and technical["automated_watermark_scan"]=="PASS" and technical["genuine_ai_motion_video"]=="YES"
    result={"episode":f"S1E{ep:02d}","mp4":str(episode),"exists":episode.is_file(),
            "sha256":sha(episode),"bytes":episode.stat().st_size,
            "duration_seconds":float(meta["format"]["duration"]),
            "resolution":f'{v.get("width")}x{v.get("height")}',"fps":v.get("avg_frame_rate"),
            "audio_sample_rate_hz":a.get("sample_rate"),"audio_channels":a.get("channels"),
            "final_qc":"PASS" if final_pass else "HOLD","checks":technical,
            "video_type":"TEMP ILLUSTRATIVE STILLS + MOSS NARRATION; NOT AI MOTION VIDEO",
            "watermark_scan":"NOT_VERIFIED","publish_approved":False}
    (out/"final-qc.json").write_text(json.dumps(result,indent=2)+"\n")
    return result

def main():
    parser=argparse.ArgumentParser(description="Run Season 1 draft factories sequentially; final cinematic QC remains fail-closed.")
    parser.add_argument("--start-episode",type=int,default=1,choices=range(1,9))
    parser.add_argument("--end-episode",type=int,default=8,choices=range(1,9))
    parser.add_argument("--moss-python",default="conda run -n moss python")
    parser.add_argument("--align-python",default="conda run -n align python")
    args=parser.parse_args()
    if args.start_episode > args.end_episode:
        parser.error("--start-episode must be <= --end-episode")
    moss_ok=check_rights()
    started=datetime.now(timezone.utc).isoformat()
    rows=[
      "# Season 1 Sequential Draft Factory Report","",
      f"- Started UTC: {started}",
      f"- Requested range: S1E{args.start_episode:02d} through S1E{args.end_episode:02d}",
      "- Order: one episode at a time; the next episode starts only after the prior episode MP4 and SHA validate.",
      "- Visual type: illustrative stills + Ken Burns + narration + subtitles; NOT genuine AI motion.",
      "- Release rule: every episode remains HOLD until genuine motion, rights, watermark, disclosure, duration, and final human QC evidence pass.",
      f"- MOSS Apache-2.0 evidence: {'VERIFIED' if moss_ok else 'NOT VERIFIED'}",""
    ]
    results=[]
    failure=None
    if not moss_ok:
        failure="MOSS_APACHE2_RIGHTS_EVIDENCE_MISSING_OR_INVALID"
    else:
        for ep in range(args.start_episode,args.end_episode+1):
            episode=f"S1E{ep:02d}"
            source_dir=Path("scripts")/episode.lower()
            missing=[str(source_dir/f"clip-{clip:02d}-dialogue.txt") for clip in CLIPS
                     if not (source_dir/f"clip-{clip:02d}-dialogue.txt").is_file()]
            if missing:
                failure=f"{episode} missing {len(missing)} dialogue source file(s): {', '.join(missing)}"
                rows += [f"## {episode}","",f"- STATUS: BLOCKED — {failure}",""]
                break
            command=[
              sys.executable,"-m","pipeline.factory_line","--episode",episode,
              "--align-python",args.align_python,"--moss-python",args.moss_python,
              "--resolution","720p"
            ]
            print(f"\n=== STARTING {episode} (sequential draft only) ===",flush=True)
            completed=subprocess.run(command,check=False)
            report_path=Path("output")/episode.lower()/"factory-line-run.json"
            final_qc_path=Path("output")/episode.lower()/"final-qc.json"
            if completed.returncode != 0 or not report_path.is_file():
                failure=f"{episode} factory process failed (exit={completed.returncode}) or run report missing"
                rows += [f"## {episode}","",f"- STATUS: HOLD — {failure}",""]
                break
            run_report=json.loads(report_path.read_text(encoding="utf-8"))
            if run_report.get("assembled") is not True:
                failure=f"{episode} assembled MP4/SHA verification did not PASS"
                rows += [f"## {episode}","",f"- STATUS: HOLD — {failure}",""]
                break
            final_qc=json.loads(final_qc_path.read_text(encoding="utf-8")) if final_qc_path.is_file() else {}
            duration=float(final_qc.get("duration_seconds",0) or 0)
            duration_ok=900 <= duration <= 1200
            result={
              "episode":episode,"draft_assembly":"PASS_HASH_VERIFIED",
              "final_qc":final_qc.get("final_qc","MISSING"),
              "duration_seconds":duration,
              "duration_15_to_20_minutes":"PASS" if duration_ok else "HOLD",
              "video_type":"TEMP_ILLUSTRATIVE_STILLS_NOT_AI_MOTION",
              "publish_approved":False
            }
            results.append(result)
            rows += [
              f"## {episode}","",
              "- Draft assembly: **PASS — MP4 and SHA-256 verified**",
              f"- Duration: {duration:.2f}s ({'15–20 minute window PASS' if duration_ok else '15–20 minute window HOLD'})",
              f"- Final QC: **{result['final_qc']}**",
              "- Visual classification: TEMP_STILLS; not genuine AI motion",
              "- Publishing: BLOCKED",""
            ]
    rows += [
      "## Summary","",
      f"- Draft assembly candidates verified: {len(results)}",
      f"- Requested episodes: {args.end_episode-args.start_episode+1}",
      f"- Factory result: {'PASS' if len(results)==args.end_episode-args.start_episode+1 and not failure else 'HOLD'}",
      f"- Failure: {failure or 'None'}",
      "- Season completion: NOT CLAIMED",
      "- Final QC: NOT CLAIMED PASS",
      "- YouTube publishing: BLOCKED",""
    ]
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text("\n".join(rows),encoding="utf-8")
    print("\n".join(rows),flush=True)
    return 1 if failure else 0

if __name__=="__main__":
    raise SystemExit(main())
