#!/usr/bin/env python3
"""Render still-image episodes to 1080p H.264/AAC using FFmpeg."""
from __future__ import annotations
import argparse, json, shutil, subprocess, tempfile, time
from pathlib import Path
from PIL import Image, ImageDraw

W, H, FPS = 1920, 1080, 24

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if p.returncode:
        raise RuntimeError(f"Command failed: {' '.join(map(str, cmd))}\n{p.stdout[-4000:]}")
    return p.stdout

def probe(path):
    return json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]))

def render_shot(image, seconds, output, preset):
    if not image.is_file():
        raise FileNotFoundError(image)
    frames = max(1, round(seconds * FPS))
    step = 0.08 / frames
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"zoompan=z='min(zoom+{step:.10f},1.08)':d=1:s={W}x{H}:fps={FPS},"
          "setsar=1,format=yuv420p")
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-framerate",str(FPS),
         "-i",str(image),"-vf",vf,"-frames:v",str(frames),"-an","-c:v","libx264",
         "-preset",preset,"-crf","20","-pix_fmt","yuv420p","-r",str(FPS),str(output)])

def render(manifest, output, preset, episode_qc):
    data = json.loads(manifest.read_text(encoding="utf-8"))
    shots = data.get("shots", [])
    if not shots:
        raise ValueError("Manifest must contain a non-empty shots array")
    total = sum(float(s.get("duration_seconds", 5)) for s in shots)
    if any(float(s.get("duration_seconds", 5)) <= 0 for s in shots):
        raise ValueError("Every shot duration must be positive")
    output.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="ffmpeg-stills-") as td:
        work = Path(td)
        segments = []
        for i, shot in enumerate(shots, 1):
            segment = work / f"shot_{i:03d}.mp4"
            render_shot((manifest.parent / shot["image"]).resolve(),
                        float(shot.get("duration_seconds", 5)), segment, preset)
            segments.append(segment)
        concat = work / "concat.txt"
        concat.write_text("".join("file '" + p.as_posix().replace("'", "'\\''") + "'\n" for p in segments), encoding="utf-8")
        silent = work / "picture.mp4"
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)])
        cmd = ["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(silent)]
        audio = data.get("audio")
        if audio:
            ap = (manifest.parent / audio).resolve()
            if not ap.is_file():
                raise FileNotFoundError(ap)
            cmd += ["-i",str(ap),"-map","0:v:0","-map","1:a:0","-af","apad","-t",f"{total:.3f}","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000"]
        else:
            cmd += ["-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=48000","-map","0:v:0","-map","1:a:0","-t",f"{total:.3f}","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000"]
        subtitles = data.get("subtitles")
        if subtitles:
            sp = (manifest.parent / subtitles).resolve()
            if not sp.is_file():
                raise FileNotFoundError(sp)
            escaped = str(sp).replace("\\", "\\\\").replace(":", "\\:")
            cmd += ["-vf",f"subtitles='{escaped}'","-c:v","libx264","-preset",preset,"-crf","20","-pix_fmt","yuv420p"]
        cmd += ["-movflags","+faststart",str(output)]
        run(cmd)
    info = probe(output)
    video = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    audio_stream = next((s for s in info["streams"] if s.get("codec_type") == "audio"), None)
    duration = float(info["format"]["duration"])
    if not video or (video.get("width"), video.get("height")) != (W,H):
        raise RuntimeError("Final render is not 1920x1080")
    if video.get("codec_name") != "h264" or not audio_stream or audio_stream.get("codec_name") != "aac":
        raise RuntimeError("Final codecs must be H.264 + AAC")
    if episode_qc and not 900 <= duration <= 1200:
        raise RuntimeError("Episode duration must be 15–20 minutes")
    elapsed = time.monotonic() - started
    return {"status":"PASS","output":str(output),"duration_seconds":round(duration,3),
            "render_wall_seconds":round(elapsed,3),"width":W,"height":H,"fps":"24/1",
            "video_codec":"h264","audio_codec":"aac",
            "estimated_17min_render_seconds":round(elapsed*1020/max(total,0.001),1),
            "shots":len(shots)}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--smoke-seconds", type=float, default=0)
    p.add_argument("--preset", default="veryfast")
    p.add_argument("--require-episode-duration", action="store_true")
    a = p.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("FFmpeg and ffprobe are required")
    if a.smoke_seconds > 0:
        with tempfile.TemporaryDirectory(prefix="ffmpeg-smoke-") as td:
            image = Path(td) / "smoke.png"
            im = Image.new("RGB",(W,H),(18,35,62))
            draw = ImageDraw.Draw(im)
            draw.rectangle((100,100,1820,980),outline=(220,230,240),width=10)
            draw.ellipse((650,180,1270,800),outline=(190,120,70),width=18)
            draw.text((140,140),"1080P FFMPEG RENDER TEST",fill=(255,255,255))
            im.save(image)
            manifest = Path(td) / "manifest.json"
            manifest.write_text(json.dumps({"shots":[{"image":str(image),"duration_seconds":a.smoke_seconds}]}))
            result = render(manifest,a.output,a.preset,False)
    else:
        if not a.manifest:
            p.error("--manifest is required unless --smoke-seconds is used")
        result = render(a.manifest.resolve(),a.output.resolve(),a.preset,a.require_episode_duration)
    receipt = a.output.with_suffix(a.output.suffix + ".receipt.json")
    receipt.parent.mkdir(parents=True,exist_ok=True)
    receipt.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))

if __name__ == "__main__":
    main()
