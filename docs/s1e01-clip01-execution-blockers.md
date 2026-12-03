# Clip 01 blockers — updated after actual pilot

**Branch:** `production/s1e01-draft-clips`
**Latest verified media run:** GitHub Actions run `47084900495`
**Status:** TEMP VIDEO PILOT GENERATED; full 2-minute clip and AI video remain outstanding.

## Blocker 1 — MOSS-TTS-Nano runtime
<badge>RESOLVED FOR PILOT</badge>
- Created `pipeline/tts_moss.py` with `--text` and `--output` arguments.
- Uses official OpenMOSS ONNX CPU runtime, pinned source commit `dc75ef90620157bc73cd2950614c79b4eba3ee01`.
- Actual Clip 01 test line: “Adrian Vale. Signature required.”
- Actual WAV: 48,000 Hz, 2 channels, PCM16, 2.72 seconds.
- WAV SHA-256: `0bbd1adfc369d42619763ca3ead3de8594c2aa715a4186b38fb40dfc22bb29ec`.
- TTS elapsed: 9.089 seconds.
- Voice preset Adam is generic output only; NOT APPROVED AS A LOCKED CHARACTER VOICE.

## Blocker 2 — proposal recovery
<badge>RESOLVED</badge>
- Found `docs/story-revision/series-story-revision-v1.md` on GitLab `main`, `production/s1e01-draft-clips` and `fix/automation-16char-qwen48khz`.
- Source commit: `2f3735a209d201ae8c524c726fa113a0b0a84bdb`.
- Exact proposal body saved in `docs/s1e01-proposal-source.md`; reconciliation details in `docs/s1e01-proposal-reconciliation.md`.
- Clip 01 script is newly authored from the proposal's S01E01 Act I; it is PROPOSAL-BASED DRAFT, NOT CANON-LOCKED, NOT RECOVERED. The missing original screenplay is still missing.

## Blocker 3 — video runtime
<badge>RESOLVED FOR TEMP STILL-BASED PILOT ONLY</badge>
- Created `pipeline/video_gen.py` using Pillow + FFmpeg.
- Actual MP4: `output/s1e01/clip01.mp4`, 10.000 seconds, 1920×1080, 30 fps, H.264 video + AAC audio.
- MP4 SHA-256: `4793d2074ff962f1539df3921e0753feb97ed8683b8ea0fa54766319395f35ae`.
- The file is explicitly TEMP VIDEO — Pillow stills + MOSS narration + burned subtitles + FFmpeg. It is NOT AI-generated motion/video.
- Final SH08 reveal frame visually rechecked: six wells remain within the box; one matte-black card in well 1; five wells empty.

## Parallel Wan2.1 1.3B split check
- Probe ran in parallel in the hosted CI runner.
- Result: `HOLD_NO_GPU_WORKER_OR_ENDPOINT`; no local CUDA GPU and no configured no-cost remote GPU endpoint.
- No Wan2.1 generation claimed. See `output/s1e01/wan21-split-probe.json`.

## Actual production timing
- Started: `2026-12-03T10:20:23.506221+00:00`
- Finished: `2026-12-03T10:20:42.002186+00:00`
- End-to-end pilot elapsed: 18.496 seconds = 0.308 minutes.
- Requested ×9 arithmetic: 2.774 minutes. This is not a valid 15–20-minute episode forecast because the tested pilot is 10 seconds, not a complete 2-minute clip.

## Still NEEDS FIX
1. Expand Clip 01 to the full 2-minute segment; current MP4 is only a 10-second technical pilot.
2. Real Wan2.1 AI video remains blocked on a GPU worker.
3. Watermark scan not run.
4. Human review pending.
5. Monetization/copyright status NOT ASSESSED; publish gate CLOSED.
6. GitHub Release not created. The MP4 is saved on the production branch; do not claim a Release asset.
7. Dropbox upload not started; no access token was provided.

No fake PASS, no main changes, no merge.
