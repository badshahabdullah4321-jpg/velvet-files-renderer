#!/usr/bin/env python3
"""Generate MOSS-TTS-Nano speech as verified 48 kHz stereo PCM16 WAV.

Uses the official OpenMOSS ONNX CPU runtime from the source checkout.
CLI: python pipeline/tts_moss.py --text "..." --output path.wav
"""
from __future__ import annotations
import argparse, hashlib, json, shutil, subprocess, sys, time, wave
from datetime import datetime, timezone
from pathlib import Path

def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def probe_wav(path: Path) -> dict:
    with wave.open(str(path),"rb") as w:
        return {"sample_rate_hz":w.getframerate(),"channels":w.getnchannels(),
                "sample_width_bytes":w.getsampwidth(),"frames":w.getnframes(),
                "duration_seconds":w.getnframes()/float(w.getframerate())}

def main() -> int:
    p=argparse.ArgumentParser(description="MOSS-TTS-Nano ONNX CPU speech generation")
    p.add_argument("--text",required=True)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--voice",default="Adam")
    p.add_argument("--source-dir",type=Path,default=Path("MOSS-TTS-Nano"))
    p.add_argument("--model-dir",type=Path,default=None)
    p.add_argument("--threads",type=int,default=2)
    p.add_argument("--seed",type=int,default=20261203)
    p.add_argument("--receipt",type=Path,default=None)
    a=p.parse_args()
    started=datetime.now(timezone.utc); t0=time.monotonic()
    out=a.output.expanduser().resolve(); out.parent.mkdir(parents=True,exist_ok=True)
    native=out.with_name(out.stem+".native.wav")
    receipt_path=(a.receipt or out.with_suffix(".tts-receipt.json")).expanduser().resolve()
    source=a.source_dir.expanduser().resolve()
    if not (source/"onnx_tts_runtime.py").is_file():
        raise SystemExit(f"OFFICIAL_MOSS_SOURCE_NOT_FOUND: expected {source/'onnx_tts_runtime.py'}")
    sys.path.insert(0,str(source))
    try:
        from onnx_tts_runtime import OnnxTtsRuntime
    except Exception as exc:
        raise SystemExit(f"MOSS_RUNTIME_IMPORT_FAILED: {type(exc).__name__}: {exc}") from exc
    runtime=OnnxTtsRuntime(model_dir=(a.model_dir or source/"models"),thread_count=a.threads,
                           max_new_frames=375,sample_mode="fixed")
    result=runtime.synthesize(text=a.text,voice=a.voice,output_audio_path=native,
        sample_mode="fixed",do_sample=True,streaming=False,max_new_frames=375,
        enable_wetext=False,enable_normalize_tts_text=False,seed=a.seed)
    native_info=probe_wav(native)
    if native_info["sample_rate_hz"]!=48000 or native_info["channels"]!=2:
        raise RuntimeError(f"Unexpected native MOSS audio format: {native_info}")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFMPEG_NOT_INSTALLED")
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(native),
                    "-ar","48000","-ac","2","-c:a","pcm_s16le",str(out)],check=True)
    final_info=probe_wav(out)
    if final_info["sample_rate_hz"]!=48000 or final_info["channels"]!=2 or final_info["sample_width_bytes"]!=2:
        raise RuntimeError(f"Final WAV verification failed: {final_info}")
    finished=datetime.now(timezone.utc)
    receipt={"receipt_type":"VELVET_CLIP01_MOSS_TTS_RECEIPT_V1",
      "status":"PASS_AUDIO_GENERATION_ONLY_NOT_CHARACTER_APPROVED",
      "started_utc":started.isoformat(),"finished_utc":finished.isoformat(),
      "elapsed_seconds":round(time.monotonic()-t0,3),"model":"OpenMOSS/MOSS-TTS-Nano ONNX CPU",
      "source_repository":"https://github.com/OpenMOSS/MOSS-TTS-Nano",
      "source_commit":"dc75ef90620157bc73cd2950614c79b4eba3ee01",
      "backend":"ONNX Runtime CPU","voice_preset":a.voice,
      "text":a.text,"native_audio":native_info,"final_audio":final_info,
      "output":str(out),"output_bytes":out.stat().st_size,"sha256":sha256(out),
      "approval":"GENERIC_TTS_OUTPUT_ONLY; NOT_APPROVED_AS_A_LOCKED_CHARACTER_VOICE"}
    receipt_path.parent.mkdir(parents=True,exist_ok=True)
    receipt_path.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
