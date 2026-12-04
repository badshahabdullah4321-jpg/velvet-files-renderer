# S1E01 full episode assembler — input contract

This is the final assembly stage for **THE BLACK INDEX — Season 1, Episode 1**. It is not a video generator. It refuses to use the old still-image/Ken Burns drafts as genuine motion.

## Required inputs (all nine clip folders)

For each `output/s1e01/clip-01` through `clip-09`:

- `motion.mp4`: genuine AI-generated motion, silent or with audio ignored by the assembler.
- `video-receipt.json`: `ai_video_generated: true`, `video_type: "AI_GENERATED_MOTION_VIDEO"`, immutable `motion_model.id` and `motion_model.revision`, output path, matching SHA-256.
- `voice.wav`: completed clip dialogue mix, 48 kHz stereo.
- `audio-receipt.json`: status `REAL_WAV_VERIFIED` (or accepted PASS status), matching SHA-256, `sample_rate_hz: 48000`, `channels: 2`.
- `captions.srt`: subtitles for that exact voice track.
- `captions.alignment.json`: WhisperX forced-alignment receipt with a forced-alignment PASS status and at least one aligned word/cue.

The motion and voice durations must agree within one second. Subtitle cues must remain within their clip. The nine voice durations together must total 900–1200 seconds.

## Verified repository state at implementation

The production-branch file inventory was checked before this assembler was added:

- Genuine-motion `motion.mp4` inputs: **0**.
- Per-clip `voice.wav` inputs in the required layout: **0**.
- Per-clip `captions.srt` inputs in the required layout: **0**.
- Existing still-image files under clip folders: **16**.
- Existing Clip 01/02 video receipts are not evidence of genuine AI motion; the recorded Clip 01 receipt explicitly identifies a temporary stills render.

Therefore this change delivers the missing final episode assembly code and its input contract, but **does not claim that S1E01 has been rendered or that the assembler has passed an end-to-end media run**. Unit tests are committed; a CI run has not been observed yet. The code must be runtime-tested once the genuine-motion clip inputs exist.

## Run

```bash
python -m pipeline.assemble_s1e01
```

Optional flags: `--root`, `--output`, `--ffmpeg`, `--ffprobe`, `--min-duration`, `--max-duration`, and `--force`.

The default output is `output/s1e01/episode.mp4`, with an external `episode.srt` and `assembly-receipt.json`. The MP4 contains H.264 1920×1080 at 30 fps, AAC 48 kHz stereo, and an embedded soft subtitle track.

## Fail-closed release separation

- Missing motion, model revision, receipt, voice, or forced alignment stops assembly.
- A stills/Ken Burns receipt is rejected even if its MP4 is 1080p.
- A successful assembly receipt means only that the nine verified inputs were technically assembled.
- Watermark scans, per-clip asset rights, model-weight licensing, AI disclosure evidence, and human viewing/listening review remain separate gates.
- The script does not create `final-qc.json`, does not mark the episode released, and never publishes to YouTube.
- Dropbox upload is not performed by this assembler; delivery is a separate step requiring the connected Dropbox upload mechanism and an approved review artifact.

No genuine-motion input clips are currently claimed as generated. This assembler cannot produce the episode until all nine clip input sets exist.
