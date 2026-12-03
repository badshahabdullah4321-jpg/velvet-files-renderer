#!/usr/bin/env python3
"""Build provisional, evenly word-weighted subtitles from Clip 01's authored dialogue.

These timestamps are estimates, not forced alignment. Human/audio review remains required.
"""
import argparse, re
from pathlib import Path

def stamp(value):
    ms=round(value*1000)
    h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--script",required=True,type=Path)
    p.add_argument("--duration",required=True,type=float)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    text=a.script.read_text(encoding="utf-8")
    block=text.split("## Dialogue",1)[1].split("## Production constraints",1)[0]
    turns=[]
    for line in block.splitlines():
        m=re.match(r"^\*\*[^*]+:\*\*\s*(.+)$",line.strip())
        if not m: continue
        raw=m.group(1).strip()
        for chunk in re.split(r"(?<=[.!?])\s+",raw):
            chunk=chunk.strip()
            if chunk: turns.append(chunk)
    if not turns: raise SystemExit("NO_DIALOGUE_TURNS_FOUND")
    counts=[len(re.findall(r"\b[\w’'-]+\b",t)) for t in turns]
    total=sum(counts); gap=0.08; usable=a.duration-gap*(len(turns)-1)
    if usable<=0: raise SystemExit("DURATION_TOO_SHORT_FOR_SUBTITLES")
    cues=[]; cursor=0.0
    for i,(line,count) in enumerate(zip(turns,counts),1):
        end=min(a.duration,cursor+usable*count/total)
        words=line.split(); wrapped=[]; current=""
        for word in words:
            candidate=(current+" "+word).strip()
            if len(candidate)>43 and current:
                wrapped.append(current); current=word
            else: current=candidate
        if current: wrapped.append(current)
        cues.append(f"{i}\n{stamp(cursor)} --> {stamp(end)}\n"+"\n".join(wrapped))
        cursor=end+gap
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text("\n\n".join(cues)+"\n",encoding="utf-8")
    print(f"captions={len(cues)} spoken_words={total} duration={a.duration:.3f} timing=ESTIMATED_NOT_FORCED_ALIGNED")
if __name__=="__main__": main()
