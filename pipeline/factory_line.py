"""Manifest-driven factory entry point. Provisional or missing canon fails closed before TTS."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path
from pipeline.episode_config import load_episode, ConfigurationError
from pipeline.retry_policy import should_retry
ROOT=Path(__file__).resolve().parents[1]
def configure_episode(episode_id: str) -> dict:
    return load_episode(episode_id)
def clip_paths(episode: dict, episode_id: str) -> list[Path]:
    count=int(episode.get("clip_count",9))
    return sorted((ROOT/"scripts"/episode_id.lower()).glob("clip-*-dialogue.txt"))[:count]
def parse_dialogue(path: Path):
    turns=[]
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        m=re.match(r"^([^:]+):\s+(.+)$",line)
        if not m: raise ValueError(f"INVALID_DIALOGUE_LINE:{path}:{line[:80]}")
        turns.append((m.group(1).strip(),m.group(2).strip()))
    return turns
def spoken_word_count(turns):
    return sum(len(re.findall(r"\b[\w’'-]+\b",text)) for _,text in turns)
def write_metadata(episode_id: str, episode: dict, number: int, source: Path, turns: list):
    out=ROOT/"output"/episode_id.lower()/f"clip-{number:02d}"
    out.mkdir(parents=True,exist_ok=True)
    metadata={"episode_id":episode_id,"clip_number":number,"source_dialogue":str(source.relative_to(ROOT)),
              "spoken_word_count":spoken_word_count(turns),"characters_in_clip":sorted({speaker for speaker,_ in turns}),
              "continuity_keys":episode.get("continuity_keys",[]),"episode_status":episode["status"],
              "factory_status":"HOLD_CANON_NOT_LOCKED" if episode["status"]!="USER_APPROVED" else "READY"}
    (out/"metadata.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    return metadata
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--episode",required=True,choices=[f"S1E{i:02d}" for i in range(1,9)])
    args=parser.parse_args()
    try: episode=configure_episode(args.episode)
    except ConfigurationError as exc:
        print(f"FACTORY_HOLD:{exc}",file=sys.stderr); return 2
    sources=clip_paths(episode,args.episode)
    if len(sources)!=int(episode.get("clip_count",9)):
        print(f"FACTORY_HOLD:EXPECTED_{episode.get('clip_count')}_CLIPS_FOUND_{len(sources)}",file=sys.stderr); return 2
    allow=set(episode.get("cast",[])) | set(episode["_master_register"].get("allowed_character_names",[]))
    expected=episode.get("dialogue_word_counts",[])
    results=[]
    for index,source in enumerate(sources,1):
        turns=parse_dialogue(source)
        unknown=sorted({speaker for speaker,_ in turns}-allow)
        if unknown: raise ConfigurationError(f"UNAPPROVED_CHARACTER:{','.join(unknown)}")
        count=spoken_word_count(turns)
        if episode.get("status")=="PROVISIONAL_NOT_CANON_LOCKED" and expected and count!=expected[index-1]:
            raise ConfigurationError(f"DIALOGUE_WORD_COUNT_OUT_OF_RANGE:{source.name}:{count}:expected_{expected[index-1]}")
        results.append(write_metadata(args.episode,episode,index,source,turns))
    report={"episode":args.episode,"episode_status":episode["status"],"clips_checked":len(results),
            "clips":results,"sorted_clip_order":True,
            "factory_result":"HOLD_CANON_NOT_LOCKED" if episode["status"]!="USER_APPROVED" else "READY_FOR_TTS",
            "tts_started":False,"youtube":"BLOCKED"}
    out=ROOT/"output"/args.episode.lower(); out.mkdir(parents=True,exist_ok=True)
    (out/"factory-line-run.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
    return 0 if episode["status"]=="USER_APPROVED" else 2
if __name__=="__main__": raise SystemExit(main())
