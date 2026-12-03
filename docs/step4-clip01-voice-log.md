# Step 4 — Clip 01 production voice log

## Dialogue
- Classification: **NEWLY AUTHORED DIALOGUE, INSPIRED BY PROPOSAL, NOT PROPOSAL TRANSCRIPT**.
- Spoken dialogue count: **277 / 277 — PASS**.
- Source: `output/s1e01/clip-01/script.md`; count receipt: `output/s1e01/clip-01/dialogue-word-count.txt`.

## GitHub Actions — MOSS voice
- Workflow run: [47101000078](https://github.com/badshahabdullah4321-jpg/velvet-files-renderer/actions/runs/47101000078)
- Run status: **SUCCESS** (push event; branch `production/s1e01-draft-clips`).
- Dependency installation: **SUCCESS**.
- Official model download: **SUCCESS**.
- MOSS generation and WAV verification: **SUCCESS**.
- Artifact upload: **SUCCESS**.
- Artifact: `s1e01-clip01-real-voice-evidence` (ID `15713854880`).
- WAV: `output/s1e01/clip-01/clip-01.wav` — exists and independently checked from downloaded artifact.
- WAV format: PCM, 48,000 Hz, 2-channel stereo, 16-bit.
- Duration: **136.72 seconds (2 minutes 16.72 seconds)**.
- Frames: `6,562,560`; file size: `26,250,284` bytes.
- SHA-256: `c260507be6b678c9eeed42d1a5ee101a9f5f376f31f283094ea7b49ee0161a11`.
- `receipt.json`: **EXISTS**; status `REAL_WAV_VERIFIED`.
- `moss-adapter-receipt.json`: **EXISTS**; status `REAL_WAV_VERIFIED`, voice `Junhao`.
- `dialogue-validation.json`: **EXISTS**; 277 spoken words, validation PASS.

## Video workflow repair (not rerun)
- Workflow file: `.github/workflows/clip01-production.yml`.
- Added root dependency installation: `python -m pip install --no-cache-dir -r requirements.txt`.
- Added editable installation of the pinned upstream package from its checkout: `python -m pip install --no-cache-dir -e .` (working directory `MOSS-TTS-Nano`).
- Removed the workflow file itself from its push path filter, so this maintenance-only change does not start a video run.
- MOSS workflow ignores docs/workflow-only commits to avoid duplicating the completed voice generation.
- Video Run `47100860393` was not rerun. The repair is saved only; its result remains FAILED/NOT_RENDERED pending a later explicitly requested test.

## Scope controls
- Google Flow test skipped; commercial clearance remains **NO**.
- Main branch untouched. No merge. No Step 5 started.
- No TinyFish payment and no Google account used.
