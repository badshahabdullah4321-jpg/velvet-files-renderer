#!/usr/bin/env python3
"""Velvet Files motion-render stage.

Honest scope: this adds controlled 2.5D-style Ken Burns camera motion and a
subtle lighting pass to the existing still-image inputs. It is NOT generative
live-action video, true depth reconstruction, character animation, HDR, or
Netflix-quality mastering. Human review remains mandatory.
"""
from __future__ import annotations
import argparse, hashlib, json, shutil, subprocess, tempfile, wave
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_W, BASE_H = 1280, 720
BURGUNDY = (90, 14, 27)

def font(size=28):
    for name in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"):
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()

def gradient(seed: int) -> Image.Image:
    im = Image.new("RGB", (BASE_W, BASE_H))
    px = im.load()
    for y in range(BASE_H):
        for x in range(BASE_W):
            shade = int(18 + 22 * (1-y/BASE_H) + 8*((x+seed*17)%BASE_W)/BASE_W)
            px[x,y] = (max(3,shade//2), max(5,shade//1), max(9,shade+18))
    return im

def rain(draw):
    for i in range(120):
        x=(i*97+31)%BASE_W; y=(i*53+19)%BASE_H
        draw.line((x,y,x-9,y+42), fill=(76,103,127), width=2)

def make_stills(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    for i in range(1,9):
        im=gradient(i); d=ImageDraw.Draw(im)
        if i==1:
            rain(d); d.rectangle((90,70,1190,650),outline=(93,110,128),width=16)
            d.line((640,70,640,650),fill=(72,91,110),width=9)
            d.line((90,360,1190,360),fill=(72,91,110),width=9)
            d.rectangle((0,610,BASE_W,BASE_H),fill=(8,10,16))
        elif i in (2,3,4):
            d.rectangle((350,60,930,700),fill=(12,15,22),outline=(94,99,110),width=8)
            d.rectangle((400,100,880,690),fill=(23,27,36),outline=(117,119,124),width=4)
            if i==3:
                d.ellipse((570,185,720,335),fill=(8,9,13))
                d.polygon([(515,660),(545,360),(755,360),(800,660)],fill=(9,11,17))
            if i==4:
                d.line((400,390,880,390),fill=(158,157,150),width=7)
                d.ellipse((825,380,850,405),fill=(164,158,142))
        elif i in (5,6,7):
            d.rectangle((0,500,BASE_W,BASE_H),fill=(20,15,17))
            d.polygon([(140,470),(1040,470),(1210,680),(30,680)],fill=(45,30,31))
            d.rounded_rectangle((380,335,900,520),radius=18,fill=BURGUNDY,outline=(125,50,59),width=5)
            if i==7:
                d.rounded_rectangle((935,380,1080,610),radius=18,fill=(9,12,19),outline=(83,93,110),width=5)
                d.ellipse((980,425,1035,480),outline=(75,115,145),width=5)
        elif i==8:
            d.rectangle((0,500,BASE_W,BASE_H),fill=(20,15,17))
            d.rounded_rectangle((250,120,1030,610),radius=24,fill=BURGUNDY,outline=(150,70,78),width=8)
            left,top,cw,ch,gap=340,190,200,180,18
            for row in range(2):
                for col in range(3):
                    x=left+col*(cw+gap); y=top+row*(ch+gap)
                    d.rounded_rectangle((x,y,x+cw,y+ch),radius=12,fill=(35,9,16),outline=(125,49,60),width=5)
                    if row==0 and col==0:
                        d.rounded_rectangle((x+38,y+34,x+162,y+146),radius=5,fill=(8,9,12),outline=(48,49,54),width=3)
        for n in range(900):
            x=(n*127+i*31)%BASE_W; y=(n*71+i*19)%BASE_H
            d.point((x,y),fill=(min(255,im.getpixel((x,y))[0]+7),)*3)
        im.save(out/f"shot{i:02d}.jpg",quality=92,optimize=True)

def probe(path: Path) -> dict:
    raw=subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],text=True)
    return json.loads(raw)

def digest(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def stamp(sec: float) -> str:
    ms=max(0,round(sec*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def run(cmd):
    subprocess.run(cmd, check=True)

def main() -> int:
    p=argparse.ArgumentParser(description="Motion-enhanced still-image render; not generative live-action video")
    p.add_argument("--audio",required=True,type=Path); p.add_argument("--output",required=True,type=Path)
    p.add_argument("--text",required=True); p.add_argument("--stills-dir",required=True,type=Path)
    p.add_argument("--duration",type=float,default=10.0); p.add_argument("--receipt",type=Path,default=None)
    p.add_argument("--srt",type=Path,default=None); p.add_argument("--exact-audio-duration",action="store_true")
    p.add_argument("--resolution",choices=("720p","1080p","1440p","4k"),default="1080p")
    p.add_argument("--fps",type=int,choices=(24,30,60),default=30)
    p.add_argument("--watermark",default="",help="Persistent draft watermark burned into every rendered frame.")
    a=p.parse_args()
    if not a.audio.is_file(): raise SystemExit(f"AUDIO_NOT_FOUND:{a.audio}")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"): raise SystemExit("FFMPEG_OR_FFPROBE_MISSING")
    with wave.open(str(a.audio),"rb") as w: audio_duration=w.getnframes()/float(w.getframerate())
    duration=audio_duration if a.exact_audio_duration else max(float(a.duration),audio_duration+0.5)
    sizes={"720p":(1280,720),"1080p":(1920,1080),"1440p":(2560,1440),"4k":(3840,2160)}
    width,height=sizes[a.resolution]; a.output.parent.mkdir(parents=True,exist_ok=True)
    a.stills_dir.mkdir(parents=True,exist_ok=True)
    if not any(a.stills_dir.glob("shot*.jpg")): make_stills(a.stills_dir)
    shots=sorted(a.stills_dir.glob("shot*.jpg"))
    if len(shots)<2: raise SystemExit("AT_LEAST_TWO_STILLS_REQUIRED")
    srt=a.output.with_suffix(".srt")
    if a.srt is not None:
        if not a.srt.is_file(): raise SystemExit(f"SUBTITLE_FILE_NOT_FOUND:{a.srt}")
        shutil.copyfile(a.srt,srt)
    else:
        cue_end=min(duration,max(0.8,audio_duration))
        srt.write_text("1\n"+stamp(0.25)+" --> "+stamp(cue_end)+"\n"+a.text.strip()+"\n",encoding="utf-8")
    segment=duration/len(shots); frames=max(1,round(segment*a.fps))
    # Alternate restrained push/pull and horizontal/vertical drift. Each shot
    # is rendered separately so the camera move resets cleanly at each cut.
    moves=[
      ("min(zoom+0.00055,1.055)","iw/2-(iw/zoom/2)-on*0.10","ih/2-(ih/zoom/2)"),
      ("if(lte(on,1),1.0,min(zoom+0.00045,1.045))","iw/2-(iw/zoom/2)+on*0.08","ih/2-(ih/zoom/2)-on*0.035"),
      ("min(zoom+0.00065,1.06)","iw/2-(iw/zoom/2)","ih/2-(ih/zoom/2)+on*0.06"),
      ("max(zoom-0.00035,1.0)","iw/2-(iw/zoom/2)-on*0.045","ih/2-(ih/zoom/2)"),
    ]
    with tempfile.TemporaryDirectory(prefix="velvet-motion-") as td:
        td=Path(td); parts=[]
        for i,img in enumerate(shots):
            part=td/f"part{i:02d}.mp4"; z,x,y=moves[i%len(moves)]
            vf=(f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                f"crop={width}:{height},zoompan=z='{z}':x='{x}':y='{y}':d=1:s={width}x{height}:fps={a.fps},"
                f"eq=brightness='0.018*sin(2*PI*t/9)':contrast=1.035:saturation=0.94,"
                f"vignette=PI/5,setsar=1,format=yuv420p")
            run(["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-framerate",str(a.fps),
                 "-i",str(img),"-vf",vf,"-frames:v",str(frames),"-an","-c:v","libx264",
                 "-preset","veryfast","-crf","20","-pix_fmt","yuv420p",str(part)])
            parts.append(part)
        concat=td/"concat.txt"
        concat.write_text("".join("file '"+str(x)+"'\n" for x in parts),encoding="utf-8")
        silent=td/"picture.mp4"
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),
             "-c","copy",str(silent)])
        subtitle_path=str(srt.resolve()).replace("\\","\\\\").replace(":","\\:")
        vf=f"fps={a.fps},scale={width}:{height},setsar=1,subtitles='{subtitle_path}':force_style='FontName=DejaVu Sans,FontSize=28,Outline=2,Shadow=1,Alignment=2,MarginV=60'"
        if a.watermark:
            watermark=a.watermark.replace("\\","\\\\").replace(":","\\:")
            vf += f",drawtext=text='{watermark}':fontcolor=white@0.96:fontsize=22:box=1:boxcolor=black@0.68:boxborderw=10:x=(w-text_w)/2:y=18"
        af=f"aresample=48000,apad=pad_dur={duration:.3f},atrim=duration={duration:.3f}"
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(silent),"-i",str(a.audio),
             "-vf",vf,"-af",af,"-map","0:v:0","-map","1:a:0","-t",f"{duration:.3f}",
             "-r",str(a.fps),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",
             "-c:a","aac","-b:a","192k","-ar","48000","-ac","2","-movflags","+faststart",str(a.output)])
    data=probe(a.output); streams=data.get("streams",[])
    v=next((x for x in streams if x.get("codec_type")=="video"),{})
    au=next((x for x in streams if x.get("codec_type")=="audio"),{})
    checks={"requested_resolution":v.get("width")==width and v.get("height")==height,
      "requested_frame_rate":v.get("avg_frame_rate")==f"{a.fps}/1",
      "audio_48khz_stereo":au.get("sample_rate")=="48000" and au.get("channels")==2,
      "mp4_nonempty":a.output.is_file() and a.output.stat().st_size>10000}
    if not all(checks.values()): raise RuntimeError(f"TECHNICAL_QC_FAILED:{checks}")
    receipt={"receipt_type":"VELVET_MOTION_STILLS_AUDIO_VIDEO_RECEIPT_V2",
      "status":"PASS_TECHNICAL_MOTION_RENDER_ONLY","timestamp_utc":datetime.now(timezone.utc).isoformat(),
      "video_type":"Motion-enhanced still images + FFmpeg + narration + subtitles",
      "ai_video_generated":False,"true_depth_reconstruction":False,"character_animation":False,
      "camera_motion":"Ken Burns zoom/pan per shot","lighting_effect":"subtle animated exposure + vignette",
      "hdr_mastered":False,"dolby_vision_mastered":False,
      "output":str(a.output),"sha256":digest(a.output),"bytes":a.output.stat().st_size,
      "duration_seconds":float(data["format"]["duration"]),"width":v.get("width"),"height":v.get("height"),
      "frame_rate":v.get("avg_frame_rate"),"video_codec":v.get("codec_name"),
      "audio_sample_rate_hz":int(au.get("sample_rate","0")),"audio_channels":au.get("channels"),
      "audio_codec":au.get("codec_name"),"subtitle_file":str(srt),"subtitle_sha256":digest(srt),
      "stills":[str(x) for x in shots],"technical_checks":checks,
      "watermark_scan":"NOT_RUN","human_review":"PENDING","monetization_status":"NOT_ASSESSED",
      "quality_claim":"NOT_CINEMATICALLY_APPROVED; source images remain still illustrations"}
    receipt_path=(a.receipt or a.output.with_suffix(".video-receipt.json")).resolve()
    receipt_path.parent.mkdir(parents=True,exist_ok=True)
    receipt_path.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2)); return 0

if __name__=="__main__": raise SystemExit(main())
