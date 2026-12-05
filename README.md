# Generic FFmpeg Renderer

This public repository contains only reusable rendering infrastructure.

## Requirements

- Python 3.12
- FFmpeg and ffprobe
- Pillow

## Render

Provide a JSON manifest with a `shots` array. Each shot contains an image path
relative to the manifest and an optional `duration_seconds` value. Optional
`audio` and `subtitles` paths are also relative to the manifest.

Example:

```json
{
  "shots": [
    {"image": "assets/frame-001.png", "duration_seconds": 5},
    {"image": "assets/frame-002.png", "duration_seconds": 5}
  ],
  "audio": "assets/audio.wav",
  "subtitles": "assets/captions.srt"
}
```

Run locally:

```bash
python scripts/render_stills_episode.py --manifest manifest.json --output render-output.mp4
```

The renderer outputs 1920x1080, 24 fps, H.264 video with AAC audio.
Production stories, scripts, media, manifests, credentials and account-specific
configuration do not belong in this repository.
