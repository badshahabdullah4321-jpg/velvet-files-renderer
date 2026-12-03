# Season 1 video quality classification

**Official label: DRAFT — Stills + Voice Slideshow**

The current `pipeline/video_gen.py` creates eight Pillow-generated still images, adds narration audio and subtitles, and encodes the result with FFmpeg. It does **not** generate AI motion video, character animation, live-action footage, or Netflix-equivalent cinematic visuals.

## Verified existing clips

| Clip | Classification | Technical verification |
|---|---|---|
| S1E01 Clip 01 | DRAFT — Stills + Voice Slideshow | 1920×1080, 30 fps, 48 kHz stereo; SHA-256 recorded in the production audit |
| S1E01 Clip 02 | DRAFT — Stills + Voice Slideshow | 1920×1080, 30 fps, 48 kHz stereo; SHA-256 recorded in the production audit |

## Release and review rules

- Every render produced by the current Pillow/FFmpeg pipeline must be labeled **DRAFT — Stills + Voice Slideshow** in its receipt and log.
- Technical resolution/frame-rate/audio checks do not establish cinematic quality, story approval, watermark clearance, or monetization eligibility.
- Do not describe these files as AI-motion video or finished/Netflix-quality episodes.
- AI-motion upgrade status: **NOT IMPLEMENTED / NOT VERIFIED**.
- Human review and publishing approval remain pending.
