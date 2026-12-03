#!/usr/bin/env python3
"""Forced-align supplied dialogue text to MOSS-generated speech using WhisperX."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import soundfile as sf
import whisperx

def stamp(seconds: float) -> str:
    ms=max(0,round(seconds*1000))
    h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--audio",required=True,type=Path)
    p.add_argument("--text",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    text=a.text.read_text(encoding="utf-8").strip()
    if not text: raise SystemExit("WHISPERX_EMPTY_TRANSCRIPT")
    info=sf.info(str(a.audio))
    device="cpu"
    model,metadata=whisperx.load_align_model(language_code="en",device=device)
    audio=whisperx.load_audio(str(a.audio))
    source=[{"start":0.0,"end":float(info.duration),"text":text}]
    aligned=whisperx.align(source,model,metadata,audio,device,return_char_alignments=False)
    words=[]
    for segment in aligned.get("segments",[]):
        for word in segment.get("words",[]):
            if word.get("start") is None or word.get("end") is None:
                continue
            token=str(word.get("word","")).strip()
            if token:
                words.append((float(word["start"]),float(word["end"]),token))
    if not words:
        raise SystemExit("WHISPERX_NO_ALIGNED_WORDS")
    cues=[]
    for index in range(0,len(words),10):
        group=words[index:index+10]
        start=max(0.0,group[0][0]); end=max(start+0.08,group[-1][1])
        cues.append(f"{len(cues)+1}\n{stamp(start)} --> {stamp(end)}\n"+" ".join(x[2] for x in group))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text("\n\n".join(cues)+"\n",encoding="utf-8")
    receipt={"status":"WHISPERX_FORCED_ALIGNMENT_PASS","audio":str(a.audio),
             "transcript":str(a.text),"aligned_word_count":len(words),
             "subtitle_cues":len(cues),"duration_seconds":float(info.duration),
             "device":device,"model_language":"en"}
    a.output.with_suffix(".alignment.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2))
if __name__=="__main__": main()
