# Three-season cinematic motion pipeline — readiness audit

**Audit base:** `b43bb1f086f5c53f1bdf7cc1f8f387a1b3932b0d` on `production/s1e01-draft-clips`  
**Status:** BLOCKED — genuine generative motion pipeline is not integrated or verified.  
**Release status:** HOLD. No episode is approved for publishing or delivery.

## What the repository currently proves

- `pipeline/video_gen.py` explicitly generates eight Pillow-made still illustrations and adds Ken Burns pan/zoom, FFmpeg encoding, narration and subtitles. Its receipt says `ai_video_generated: false`.
- `pipeline/season1_factory.py` and `pipeline/factory_line.py` also label their visual output as temporary stills, not AI motion.
- The active workflow is named S1E01 Factory Line, runs only `pipeline.factory_line --episode S1E01`, and requests 720p. It does not orchestrate all 8 episodes, much less all 3 seasons.
- The tracked repository contains Season 1 dialogue paths only. No Season 2 or Season 3 scripts, production folders, episode assemblies or final-QC receipts were found in this branch tree.
- The recorded Wan2.1 probe says the GitHub-hosted runner has no CUDA GPU, no GPU name/VRAM, and no configured no-cost remote GPU endpoint.
- MOSS TTS Apache-2.0 evidence exists for the speech software and two hashed model repositories. It does not clear a video-generation model, generated visuals, stock assets, fonts, sound effects or every third-party input.
- The existing Clip 01 watermark note is HOLD: a sampled visual check found no obvious visible logo in the sampled frames, but exhaustive detection and a corrected render were not verified.
- Existing Clip 01 receipts say the YouTube AI disclosure is required, but the actual YouTube Studio AI-use selection is not evidenced. The old final-QC receipt is technical-only and records watermark scan NOT_RUN and human review PENDING.

## Recommended genuine-motion engine candidate

Wan2.2 TI2V-5B is a practical open-weight candidate for a first motion proof: the official model card describes text/image-to-video at 720p and 24 fps and documents a single-GPU run requiring at least 24 GB VRAM. Its model card states Apache-2.0 licensing for the model. This does **not** make the current CPU-only GitHub runner capable of running it.

- Official model card: https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B
- Official code: https://github.com/Wan-Video/Wan2.2
- Native output is 1280×704 at 24 fps, not native 1920×1080 at 30 fps. A later upscale/frame-rate conversion can produce a 1080p30 delivery master, but must be disclosed in the technical receipt as an upscale/interpolation, not native 1080p model output.
- A real test still needs a compatible GPU worker with at least 24 GB VRAM, pinned model revision and weight hashes, and a successful generated MP4. No paid endpoint or billing has been configured or used.

## Required release evidence (fail closed)

Every clip must have:
1. A motion receipt proving an AI video model actually generated the moving frames; model ID, immutable revision, output path and matching SHA-256.
2. Video-model license and weight-hash evidence, plus per-clip rights evidence for all third-party assets.
3. A watermark-scan receipt tied to that exact MP4 hash, with method and sampled-frame count; visual human review remains separately required.
4. An episode AI-disclosure receipt recording the required YouTube Studio AI-use choice.
5. An assembly receipt proving all 9 clips were joined, and a 15–20 minute episode master.
6. Final QC proving 1920×1080, 30 fps, 48 kHz stereo, subtitles, matching hashes, approved human review and all upstream gates PASS.

The new `pipeline/cinematic_release_gate.py` enforces these requirements. The active S1E01 workflow calls it before any delivery step. Until the actual motion worker and receipts exist, it will correctly return HOLD and prevent Dropbox/Release delivery.

## Three-season scope

The reusable gate accepts Seasons 1, 2 and 3, 8 episodes per season, and 9 clips per episode. The current workflow invocation checks S1E01 only. A complete series audit requires the corresponding production sources and actual outputs for all 24 episodes; Seasons 2 and 3 are currently missing from this branch.

## Final status

| Requirement | Status |
|---|---|
| Genuine AI motion generator integrated | NOT IMPLEMENTED |
| GPU worker / Wan2.2 inference verified | BLOCKED — no GPU endpoint |
| 1080p30 master pipeline | PARTIAL — FFmpeg can encode stills; true motion master unverified |
| Watermark scans for all clips | NOT VERIFIED |
| AI disclosure evidence | PARTIAL — policy noted; Studio selection not evidenced |
| Video-model and all asset rights | NOT VERIFIED |
| 9-clip episode assembly + 15–20 min check | NOT VERIFIED |
| Final QC across 24 episodes | NOT VERIFIED |
| Publishing authorization | NO |

This audit intentionally does not label any missing or unverified stage PASS.
