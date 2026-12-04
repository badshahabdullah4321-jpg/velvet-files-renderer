# S1E01 GPU POC — Audit and next actions

Updated: 2026-12-04

## Verified state

- GitHub Actions workflow run 47238093070 completed with failure.
- The failure occurred before the Kaggle CLI submission: the input `The Dominions` was rejected because it is a display name containing spaces, not a valid Kaggle handle.
- `KAGGLE_API_TOKEN` was present as a configured Actions secret according to the run log (the value was masked).
- `run_gpu=false`; no Kaggle GPU execution was requested by this run.
- Therefore, no notebook upload and no GPU generation are confirmed by this run.
- The S1E01 Clip 01 genuine-motion MP4 remains NOT GENERATED.

## Notebook audit findings

The current notebook is a scaffold, not runtime-validated production automation.

1. Its Wan 2.1 T2V-1.3B fallback generates at 832×480, not the approved 720p genuine-motion POC target.
2. It sets `FPS=24`, while the project delivery target is 30 FPS.
3. Its current Real-ESRGAN stage upscales 480p frames directly to 1920×1080; this does not meet the agreed 720p-motion-then-1080p-upscale route.
4. The Wan 2.2 TI2V-5B route is explicitly skipped on the reported 16 GB T4; no verified compatible quantized loader is configured.
5. The notebook must not be launched for GPU generation until a 720p-capable, T4-compatible Wan route is verified and the frame-rate/output path is corrected.
6. No still-image or Ken Burns fallback is allowed.

## Safe next steps

1. Obtain the exact public Kaggle profile URL or handle. Do not infer a handle from the display name.
2. Re-run the workflow with `run_gpu=false` to validate authentication and upload only.
3. Independently validate a T4-compatible 720p genuine-motion model route, its exact checkpoint/license, memory use, and loader compatibility.
4. Correct the notebook to 30 FPS and the approved 720p → 1080p output route before any GPU execution.
5. Run the 5-second Clip 01 POC only after the user explicitly authorizes GPU quota use.
6. Require actual MP4, ffprobe metadata, SHA-256, watermark scan, and human visual review. Publishing remains blocked pending explicit user approval.

## Locked constraints

- Free routes only; no paid top-ups or subscriptions.
- No multi-account quota evasion, VRAM pooling, or hidden quota bypass.
- No GPU run without explicit user approval.
- No claim of completion without verifiable output artifacts.
- YouTube publishing remains blocked until user approval.
