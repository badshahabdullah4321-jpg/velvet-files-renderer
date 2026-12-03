#!/usr/bin/env python3
"""Clip 03 720p stills+voice draft render and quality enhancement."""
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter
import argparse, subprocess, json, hashlib, wave, tempfile, time, statistics, re

def run(cmd):
    return subprocess.run(cmd, check=True, text=True, capture_output=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def edge_score(p):
    im=Image.open(p).convert("L").filter(ImageFilter.FIND_EDGES)
    vals=list(im.resize((320,180)).getdata())
    return round(statistics.pvariance(vals),3)
def probe(p):
    return json.loads(run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)]).stdout)
def main():
    a=argparse.ArgumentParser()
    a.add_argument("--audio",required=True); a.add_argument("--dialogue",required=True)
    a.add_argument("--outdir",default="output/s1e01/clip-03")
    x=a.parse_args(); out=Path(x.outdir); out.mkdir(parents=True,exist_ok=True)
    from pipeline.video_gen import make_stills
    raw=out/"stills-before"; enhanced=out/"stills-enhanced"
    make_stills(raw)
    enhanced.mkdir(exist_ok=True)
    for src in sorted(raw.glob("shot*.jpg")):
        im=Image.open(src).convert("RGB")
        im=ImageEnhance.Sharpness(im).enhance(1.25)
        im=ImageEnhance.Contrast(im).enhance(1.07)
        im=ImageEnhance.Color(im).enhance(1.08)
        im.save(enhanced/src.name,quality=94,optimize=True)
    with wave.open(x.audio,"rb") as w: duration=w.getnframes()/w.getframerate()
    srt=out/"clip03.srt"
    # Provisional readable subtitle card; exact word alignment remains pending.
    srt.write_text("1\n00:00:00,500 --> "+stamp(min(duration,6.0))+"\nTHE COURIER'S SECOND RECEIPT\n",encoding="utf-8")
    before=out/"clip03-720p-before-enhance.mp4"
    after=out/"clip03-720p-enhanced.mp4"
    def render(folder,dest,filters):
        with tempfile.TemporaryDirectory() as td:
            listing=Path(td)/"concat.txt"; seg=duration/8
            rows=[]
            for p in sorted(folder.glob("shot*.jpg")):
                rows += ["file '"+str(p.resolve())+"'",f"duration {seg:.6f}"]
            rows += ["file '"+str(sorted(folder.glob('shot*.jpg'))[-1].resolve())+"'"]
            listing.write_text("\n".join(rows)+"\n")
            vf="fps=30,scale=1280:720:flags=lanczos,setsar=1"
            if filters: vf += ","+filters
            run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(listing),"-i",x.audio,
                 "-vf",vf,"-af",f"aresample=48000,apad,atrim=duration={duration:.4f}",
                 "-t",f"{duration:.4f}","-r","30","-c:v","libx264","-preset","veryfast","-crf","20",
                 "-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-ac","2","-movflags","+faststart",str(dest)])
    t=time.time(); render(raw,before,""); before_sec=round(time.time()-t,2)
    t=time.time(); render(enhanced,after,"unsharp=5:5:0.8:5:5:0.0,hqdn3d=1.5:1.5:6:6,eq=brightness=0.02:contrast=1.08:saturation=1.12"); after_sec=round(time.time()-t,2)
    meta=probe(after); v=next(s for s in meta["streams"] if s["codec_type"]=="video"); au=next(s for s in meta["streams"] if s["codec_type"]=="audio")
    assert (v["width"],v["height"],v["avg_frame_rate"])==(1280,720,"30/1")
    assert au["sample_rate"]=="48000" and au["channels"]==2
    log={"label":"DRAFT - 720p Enhanced","resolution":"1280x720","fps":"30/1","duration_seconds":float(meta["format"]["duration"]),
      "before":{"file":str(before),"bytes":before.stat().st_size,"sha256":sha(before),"render_seconds":before_sec,"sharpness_score":edge_score(next(raw.glob("shot*.jpg")))},
      "after":{"file":str(after),"bytes":after.stat().st_size,"sha256":sha(after),"render_seconds":after_sec,"sharpness_score":edge_score(next(enhanced.glob("shot*.jpg")))},
      "pillow":["Sharpness 1.25x","Contrast 1.07x","Color 1.08x"],
      "ffmpeg":["unsharp=5:5:0.8:5:5:0.0","hqdn3d=1.5:1.5:6:6","eq=brightness=0.02:contrast=1.08:saturation=1.12"],
      "visual_check":"automated still edge-score only; human visual review pending","status":"RENDERED_DRAFT"}
    (out/"enhancement-log.json").write_text(json.dumps(log,indent=2)+"\n")
    print(json.dumps(log,indent=2))
def stamp(s):
    ms=round(s*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); sec,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{sec:02},{ms:03}"
if __name__=="__main__": main()
