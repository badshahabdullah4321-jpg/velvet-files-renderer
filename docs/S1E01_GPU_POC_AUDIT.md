# S1E01 GPU POC — Audit and next actions

Updated: 2026-12-04

## Verified GitHub Actions state

- Workflow run #4 (ID 47238093070) completed with failure.
- The submitted input was the display name `The Dominions`, which contains spaces and is not accepted as a Kaggle username/handle.
- The failure occurred before a successful Kaggle notebook submission. No Kaggle upload is confirmed.
- `run_gpu=false`; no Kaggle GPU execution was requested by this run.
- The GitHub workflow now accepts either the exact Kaggle handle or a public profile URL such as `https://www.kaggle.com/<handle>`; it extracts and validates the handle before creating metadata.
- Never infer a Kaggle handle from a display name.

## Model / resolution verification

The official Wan 2.1 documentation lists T2V-1.3B as a 480p model and marks its 1.3B task as unsupported for 720p in the task-resolution table. It notes that 1.3B may produce 720p but with less stable results; its recommended operating point is 480p. Sources:
- https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers
- https://github.com/Wan-Video/Wan2.1

The approved project POC requires genuine 720p motion followed by 1080p upscale and 30 fps delivery. Therefore the currently coded 832x480 Wan 2.1 1.3B route is not an acceptable silent substitute.

## Notebook changes committed

- Final delivery target is explicitly 1920x1080 at 30 fps.
- Native generation cadence is separated from final delivery fps.
- The 30 fps export uses FFmpeg motion interpolation; interpolation artifacts still require visual review.
- The current 832x480 model configuration now fails closed before model weights are loaded. This prevents accidental GPU quota use on an unapproved lower-resolution route.
- Wan 2.2 Q4 remains unavailable until an exact checkpoint, loader compatibility, license notice, model size and T4 memory behavior are independently verified.
- Notebook remains a scaffold; it has not been runtime-tested on Kaggle.

## QC tool added

`tools/clip01_qc.py` checks a generated MP4 for:
- 1920x1080 dimensions
- 30 fps
- 5-second duration (±0.10 seconds)
- non-empty file
- actual SHA-256

Watermark, motion quality, canon, commercial rights and human review remain separate manual gates.

## Remaining blockers

1. Exact Kaggle public profile URL or handle is needed to retry upload-only.
2. A verified 720p-native Wan route and T4-compatible loader are needed before GPU generation.
3. User must explicitly authorize GPU quota use before any generation run.
4. Actual MP4, metadata, SHA-256, watermark review and human visual approval are still missing.

## Locked constraints

- Free routes only; no paid top-ups or subscriptions.
- No multi-account quota evasion, VRAM pooling or hidden quota bypass.
- No GPU run without explicit user approval.
- No claim of completion without verifiable output artifacts.
- YouTube publishing remains blocked until user approval.
