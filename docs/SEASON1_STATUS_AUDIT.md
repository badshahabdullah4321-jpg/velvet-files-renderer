# THE BLACK INDEX — Season 1 status audit

Updated: 2026-12-04

## Verified source structure

- The `production/s1e01-draft-clips` branch contains nine clip-dialogue files for each of S1E01 through S1E08.
- The Season 1 episode registry does **not** canon-lock all eight episodes:
  - S1E01: USER_APPROVED.
  - S1E02: PROVISIONAL_NOT_CANON_LOCKED; title conflict is recorded (`The Empty Well` vs source title `The Missing Index`).
  - S1E03–S1E08: registry status is MISSING.
- Therefore, the presence of dialogue fragments is not proof that an episode is canon-locked, fully scripted, rendered, or complete.
- Main branch now contains the S1E01 nine-clip dialogue set, episode registry, canon master register, S1E01 prompt pack, and S1E01 clip tracker. The remaining episode dialogue source files remain on the production branch pending a controlled sync/review.

## Verified production evidence

- The Season 1 factory report records one S1E01 draft assembly at 1071.13 seconds (within the 15–20 minute duration window).
- That draft is explicitly classified as `TEMP_STILLS` / illustrative stills + Ken Burns + narration + subtitles. It is **not genuine AI motion**.
- S1E01 final QC is HOLD and YouTube publishing is BLOCKED.
- S1E02 factory process failed with exit code 1 or its run report is missing. No verified S1E02 final MP4 is recorded.
- The factory report does not claim Season 1 completion.
- A draft MP4 and WAV/SRT assets exist in the production branch for S1E01 Clip 01, but the still-based draft is not accepted as the genuine-motion POC or final episode master.

## Episode-level release status

| Episode | Canon/script status | Video status | Release |
|---|---|---|---|
| S1E01 | User-approved; nine clip dialogue files present | 15–20 min still-based draft exists; genuine motion POC not run | HOLD |
| S1E02 | Provisional; title conflict; dialogue fragments present | Factory failed / report missing | HOLD |
| S1E03 | Registry says MISSING; dialogue fragments present | No verified final MP4 | HOLD |
| S1E04 | Registry says MISSING; dialogue fragments present | No verified final MP4 | HOLD |
| S1E05 | Registry says MISSING; dialogue fragments present | No verified final MP4 | HOLD |
| S1E06 | Registry says MISSING; dialogue fragments present | No verified final MP4 in inspected factory report | HOLD |
| S1E07 | Registry says MISSING; dialogue fragments present | No verified final MP4 | HOLD |
| S1E08 | Registry says MISSING; dialogue fragments present | No verified final MP4 | HOLD |

## Automation status

- Kaggle Actions run #4 failed before confirmed Kaggle notebook upload because the supplied display name `The Dominions` is not a valid username/handle.
- The workflow now accepts an exact Kaggle handle or public Kaggle profile URL. The exact handle is never inferred from a display name.
- The Kaggle secret is a user-managed Actions secret; never paste it into chat.
- The user has approved a revised POC route: Wan 2.1 T2V-1.3B at 832×480 / 81 frames / 16 fps, Real-ESRGAN x2plus to 1664×960, RIFE 2x interpolation, then FFmpeg 30 fps / 1920×1080 / 5.00-second export.
- RIFE doubles 16 fps to 32 fps; the final conversion resamples 32 to 30 fps while trimming the clip. RIFE frames are interpolated estimates, not newly generated Wan motion.
- Notebook code now stops if RIFE pretrained weights are missing. Exact RIFE weight provenance/licensing is not yet verified.
- The pipeline has not been runtime-tested on Kaggle. No GPU generation or final MP4 is claimed.
- No GPU generation has been run by the failed upload-only workflow.
- No verified Google Drive review upload or Dropbox upload is recorded.
- TinyFish browser automation is blocked by its negative wallet balance and is not part of the free workflow.

## What must happen before any GPU run

1. Supply the public Kaggle profile URL or exact handle, then retry upload-only with GPU disabled.
2. Independently validate a 720p-native Wan checkpoint, its exact loader compatibility, license notice, model size and actual T4 VRAM behavior.
3. Runtime-test the notebook's dependencies and preflight without starting a GPU generation.
4. Obtain explicit user approval before any GPU quota-consuming render.
5. Require a real generated-motion MP4, ffprobe metadata, SHA-256, watermark review and human visual QC.

## Non-negotiable release gates

- No still-image/Ken Burns clip may be labelled genuine AI motion.
- No episode may be marked complete based only on dialogue files, temporary MP4s or an Actions artifact.
- No publishing until the user explicitly approves the completed Season 1.
- Free routes only; no paid top-ups, subscriptions, multi-account quota evasion or VRAM pooling.
