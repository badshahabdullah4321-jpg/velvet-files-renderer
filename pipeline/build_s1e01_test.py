#!/usr/bin/env python3
"""S1E01 user-test build: MOSS voice + WhisperX alignment + Pillow/Ken Burns slideshow."""
from __future__ import annotations
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
import soundfile as sf
from pipeline.factory_line import parse_dialogue, spoken_word_count
from pipeline.episode_config import load_episode

EXPECTED=[277,277,270,266,269,261,252,256,250]
WATERMARK="INTERIM DRAFT - STILLS + VOICE SLIDESHOW - NOT FINAL"
ROOT=Path(__file__).resolve().parents[1]

def run(cmd):
    subprocess.run([str(x) for x in cmd],check=True,cwd=ROOT)

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def probe(path: Path) -> dict:
    return json.loads(subprocess.check_output(
        ["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],
        text=True,cwd=ROOT))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir",type=Path,default=ROOT/"output/s1e01/test-build")
    p.add_argument("--whisperx-python",type=Path,required=True)
    a=p.parse_args()
    episode=load_episode("S1E01")
    if episode.get("status")!="USER_APPROVED":
        raise SystemExit("S1E01_NOT_USER_APPROVED")
    if not (ROOT/"models/MOSS-TTS-Nano-100M-ONNX").is_dir():
        raise SystemExit("MOSS_TTS_MODEL_NOT_FOUND")
    if not (ROOT/"models/MOSS-Audio-Tokenizer-Nano-ONNX").is_dir():
        raise SystemExit("MOSS_AUDIO_TOKENIZER_MODEL_NOT_FOUND")
    out=(ROOT/a.output_dir).resolve() if not a.output_dir.is_absolute() else a.output_dir.resolve()
    out.mkdir(parents=True,exist_ok=True)
    clip_paths=sorted((ROOT/"scripts/s1e01").glob("clip-*-dialogue.txt"))
    if len(clip_paths)!=9: raise SystemExit(f"S1E01_EXPECTED_9_DIALOGUE_FILES_FOUND_{len(clip_paths)}")
    clip_receipts=[]
    videos=[]
    for index,path in enumerate(clip_paths,1):
        turns=parse_dialogue(path)
        count=spoken_word_count(turns)
        expected=EXPECTED[index-1]
        if count!=expected:
            raise SystemExit(f"DIALOGUE_WORD_COUNT_MISMATCH:{path.name}:{count}:expected_{expected}")
        text=" ".join(spoken for _,spoken in turns)
        if not text: raise SystemExit(f"NO_SPOKEN_DIALOGUE:{path.name}")
        clip_dir=out/f"clip-{index:02d}"
        clip_dir.mkdir(parents=True,exist_ok=True)
        text_path=clip_dir/"dialogue.txt"
        text_path.write_text(text+"\n",encoding="utf-8")
        wav=clip_dir/"voice.wav"
        run([sys.executable,"pipeline/tts_moss.py","--text",text,"--output",wav,
             "--receipt",clip_dir/"moss-tts-receipt.json","--voice","Junhao","--model-dir","models"])
        audio_info=sf.info(str(wav))
        srt=clip_dir/"aligned.srt"
        run([a.whisperx_python,"pipeline/whisperx_align.py","--audio",wav,"--text",text_path,"--output",srt])
        title=path.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        mp4=clip_dir/"clip-test.mp4"
        run([sys.executable,"pipeline/video_gen.py","--audio",wav,"--output",mp4,
             "--text",title,"--stills-dir",clip_dir/"stills","--duration",str(audio_info.duration),
             "--exact-audio-duration","--srt",srt,"--receipt",clip_dir/"video-receipt.json",
             "--resolution","720p","--fps","24","--watermark",WATERMARK])
        details=probe(mp4)
        video=next(x for x in details.get("streams",[]) if x.get("codec_type")=="video")
        if video.get("width")!=1280 or video.get("height")!=720 or video.get("avg_frame_rate")!="24/1":
            raise SystemExit(f"CLIP_TECHNICAL_QC_FAILED:{path.name}:{video}")
        videos.append(mp4)
        clip_receipts.append({"clip":index,"dialogue_file":str(path.relative_to(ROOT)),
          "spoken_word_count":count,"expected_word_count":expected,"word_count_pass":True,
          "speaker_turns":len(turns),"voice_wav_sha256":sha(wav),
          "voice_duration_seconds":float(audio_info.duration),"aligned_srt_sha256":sha(srt),
          "mp4":str(mp4.relative_to(ROOT)),"mp4_sha256":sha(mp4),
          "resolution":"1280x720","fps":"24","watermark":WATERMARK,
          "render_type":"Pillow-generated stills + Ken Burns camera movement + MOSS narration; not generative live-action video"})
    concat=out/"concat.txt"
    concat.write_text("".join(f"file '{video.resolve()}'\n" for video in videos),encoding="utf-8")
    episode_mp4=out/"S1E01-TEST-720p-24fps.mp4"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0",
         "-i",concat,"-c:v","libx264","-preset","veryfast","-crf","20",
         "-pix_fmt","yuv420p","-r","24","-c:a","aac","-b:a","192k",
         "-movflags","+faststart",episode_mp4])
    details=probe(episode_mp4)
    video=next(x for x in details.get("streams",[]) if x.get("codec_type")=="video")
    duration=float(details["format"]["duration"])
    if video.get("width")!=1280 or video.get("height")!=720 or video.get("avg_frame_rate")!="24/1":
        raise SystemExit(f"EPISODE_TECHNICAL_QC_FAILED:{video}")
    receipt={"status":"S1E01_TEST_BUILD_SUCCESS","episode":"S1E01",
      "episode_status":"USER_APPROVED","dialogue_changed":False,
      "clip_count":len(clip_receipts),"clips":clip_receipts,
      "episode_mp4":str(episode_mp4.relative_to(ROOT)),
      "episode_sha256":sha(episode_mp4),"duration_seconds":duration,
      "resolution":"1280x720","fps":"24","watermark":WATERMARK,
      "build_type":"INTERIM STILLS + VOICE SLIDESHOW; NOT FINAL CINEMATIC VIDEO",
      "tts":"MOSS-TTS-Nano ONNX CPU","alignment":"WhisperX forced alignment",
      "visuals":"Pillow stills with Ken Burns movement; FFmpeg H.264/AAC assembly",
      "youtube":"BLOCKED","publishing":"NOT_PERFORMED"}
    (out/"build-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2))
if __name__=="__main__": main()
