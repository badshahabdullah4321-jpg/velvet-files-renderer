#!/usr/bin/env python3
"""WhisperX forced alignment for exact authored dialogue against the supplied WAV."""
import argparse, json, re, subprocess
from pathlib import Path
import whisperx

def stamp(sec):
    ms=round(float(sec)*1000)
    h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def extract(path):
    text=path.read_text(encoding="utf-8")
    block=text.split("## Dialogue",1)[1].split("## Production constraints",1)[0]
    turns=[]
    for line in block.splitlines():
        m=re.match(r"^\*\*[^*]+:\*\*\s*(.+)$",line.strip())
        if m and m.group(1).strip(): turns.append(m.group(1).strip())
    return turns

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--audio",required=True,type=Path)
    p.add_argument("--script",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--receipt",required=True,type=Path)
    a=p.parse_args()
    turns=extract(a.script)
    if not turns: raise SystemExit("NO_DIALOGUE_FOUND")
    info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-of","json",str(a.audio)],text=True))
    duration=float(info["format"]["duration"])
    audio=whisperx.load_audio(str(a.audio))
    model,metadata=whisperx.load_align_model(language_code="en",device="cpu")
    segments=[{"start":0.0,"end":duration,"text":" ".join(turns)}]
    aligned=whisperx.align(segments,model,metadata,audio,"cpu",return_char_alignments=False)
    words=aligned.get("word_segments",[])
    good=[w for w in words if w.get("start") is not None and w.get("end") is not None and w.get("word","").strip()]
    expected=len(re.findall(r"\b[\w’'-]+\b"," ".join(turns)))
    if len(good)<max(1,int(expected*0.90)):
        raise SystemExit(f"FORCED_ALIGNMENT_INCOMPLETE:{len(good)}_aligned_words_of_{expected}")
    cues=[]; group=[]
    for w in good:
        group.append(w)
        token=w["word"].strip()
        end_sentence=bool(re.search(r"[.!?…][\"')\]]*$",token))
        chars=sum(len(x["word"].strip()) for x in group)+max(0,len(group)-1)
        if end_sentence or len(group)>=7 or chars>=42:
            cues.append(group); group=[]
    if group: cues.append(group)
    rows=[]
    for cue in cues:
        start=max(0.0,float(cue[0]["start"]))
        end=min(duration,float(cue[-1]["end"]))
        if end<=start: continue
        lines=[]; current=""
        for item in cue:
            word=item["word"].strip()
            candidate=(current+" "+word).strip()
            if len(candidate)>43 and current:
                lines.append(current); current=word
            else: current=candidate
        if current: lines.append(current)
        rows.append(f"{len(rows)+1}\n{stamp(start)} --> {stamp(end)}\n"+"\n".join(lines))
    if not rows: raise SystemExit("NO_VALID_FORCED_ALIGNMENT_CUES")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text("\n\n".join(rows)+"\n",encoding="utf-8")
    receipt={
      "status":"FORCED_ALIGNMENT_PASS","aligner":"WhisperX wav2vec2 forced aligner",
      "language":"en","audio_path":str(a.audio),"audio_duration_seconds":duration,
      "script_path":str(a.script),"speaker_turns":len(turns),
      "script_spoken_words":expected,"aligned_word_segments":len(good),
      "total_word_segments":len(words),"subtitle_cues":len(rows),
      "srt_path":str(a.output),
      "timing_source":"WAV waveform forced alignment; not estimated word weighting"
    }
    a.receipt.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2))
if __name__=="__main__": main()
