# S1E01 Clip 01 — approved 480p to 1080p POC route

Updated: 2026-12-04

**Runtime correction:** Wan 2.1 480p scheduler shift is set to `3.0` in the notebook, matching the current Diffusers Wan guidance. The T4 generation test is still pending.

## Locked test pipeline

1. **Genuine motion generation:** Wan 2.1 T2V-1.3B Diffusers at 832×480, 81 frames, encoded at 16 fps. The Wan 2.1 model card identifies T2V-1.3B as the 480p model; do not describe it as native 720p or native 1080p.
2. **Spatial upscale:** Real-ESRGAN x2plus, producing 1664×960 frames.
3. **Frame interpolation:** RIFE ECCV2022, 2x interpolation. At 16 fps input, the RIFE output cadence is 32 fps by default. This is estimated/interpolated motion, not new Wan-generated motion.
4. **Delivery conversion:** FFmpeg converts 32 fps to 30 fps, scales proportionally to fill 1920×1080, crops the small vertical excess (no stretching), and trims to exactly 5.00 seconds / 150 frames.

The 81-frame Wan sequence is a 4k+1 temporal frame count. At 16 fps its encoded duration is approximately 5.0625 seconds; the final 5.00-second export is trimmed after interpolation. The source aspect ratio 832:480 is 1.7333, slightly narrower than 16:9; fill-and-crop preserves geometry.

## Important limits / gates

- RIFE interpolation is not native generated motion and may introduce warping, ghosting or temporal artifacts. Human review is mandatory.
- The notebook clones the RIFE code repository but intentionally stops if pretrained `.pkl` weights are absent from `rife/train_log/`. The RIFE repository code is MIT licensed; exact pretrained-weight provenance and licensing must be verified separately before release.
- The pipeline has been edited but not runtime-tested on Kaggle. No model weights were downloaded, no GPU generation was run, and no MP4 was produced by this commit.
- Wan model loading, dependency compatibility, T4 VRAM behavior, Real-ESRGAN x2 runtime, RIFE weight availability and final visual quality remain unverified.
- Final QC must include 1920×1080, 30 fps, exactly 5 seconds, 150 frames, SHA-256, watermark scan and human visual approval.
- Publishing remains blocked until user approval.

## Official technical references

- Wan 2.1 model/resolution documentation: https://github.com/Wan-Video/Wan2.1
- Real-ESRGAN model names and x2plus support: https://github.com/xinntao/Real-ESRGAN
- RIFE ECCV2022 README and CLI: https://github.com/hzwer/ECCV2022-RIFE
- RIFE license: https://github.com/hzwer/ECCV2022-RIFE/blob/main/LICENSE
