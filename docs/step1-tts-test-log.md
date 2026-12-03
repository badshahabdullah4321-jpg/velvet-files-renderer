# Step 1 — MOSS TTS smoke-test evidence

- Date: 2026-12-03
- Workflow run: 47093529395
- Workflow: MOSS TTS Step 1 Smoke Test
- Branch: production/s1e01-draft-clips
- Tested commit: 2a2b40076f603d99c644c2a9dfaa9ae2888cc41b
- Final result: SUCCESS
- Checkout: PASS
- Miniconda setup: PASS
- Dependency installation: PASS
- Official MOSS source checkout: PASS
- Official Hugging Face ONNX model weights download and checksum manifest: PASS
- Exact test WAV generation and verification: PASS
- Artifact upload: PASS
- Artifact: moss-tts-step1-evidence (ID 15711212513)

## WAV verification

- File: output/test/test-moss.wav
- Exists in downloaded artifact: YES
- Size: 645,164 bytes
- Format: uncompressed PCM WAV
- Sample rate: 48,000 Hz
- Channels: 2 (stereo)
- Frames: 161,280
- Duration: 3.36 seconds
- SHA256: 5149244f1608ac8ee606d649c15975b48ab9467fb7757117a26c82041edf5833

The SHA256 above was independently recalculated from the downloaded WAV and matches test-moss-sha256.txt in the artifact.

## Separate automatic Clip 01 workflow result (not Step 2 authorization)

- Run: 47093529079
- Workflow: .github/workflows/clip01-production.yml
- Trigger: push (automatic side-effect of the branch push)
- Final result: FAILED
- wan21-split-probe job: SUCCESS
- clip01 job: FAILED
- FFmpeg install: PASS
- MOSS ONNX CPU dependencies: PASS
- Pinned official MOSS source fetch: PASS
- Generation step: FAILED before a valid clip render
- Exact error:
  `tts_moss.py: error: unrecognized arguments: --receipt output/s1e01/clip01-tts-receipt.json`
- Exit: 2
- Runner reported CalledProcessError because `pipeline/clip01_runner.py` invoked `pipeline/tts_moss.py` with unsupported `--receipt` argument.
- The run receipt classified video as NOT_RENDERED and ai_video_generated=false. No successful Clip 01 render is claimed.

## Scope / integrity

- This document records run evidence only.
- No main-branch change and no merge were performed as part of this evidence update.
- Step 2 is not started or authorized by this report.
