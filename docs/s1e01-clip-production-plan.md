# S1E01 clip production plan

**Status:** Clip 01 has a real 10-second TEMP VIDEO pilot. The planned 2-minute segment is not complete.
**Episode target:** 15–20 minutes.
**Working segmentation:** 9 × 2-minute clips = 18-minute episode.
**Delivery target:** 1920×1080, 16:9, 30 fps, H.264 + AAC.
**Audio target:** MOSS-TTS-Nano, 48 kHz stereo WAV.
**Excluded:** Kaggle, FLUX, paid generation, unapproved API credits.
**Canonical roster:** C01–C16.

## Clip 01 pilot — actual execution
- Story source: owner-approved proposal recovered from GitLab and copied verbatim to `docs/s1e01-proposal-source.md`; source commit `2f3735a209d201ae8c524c726fa113a0b0a84bdb`.
- Script: newly authored from S01E01 Act I proposal; PROPOSAL-BASED DRAFT, NOT CANON-LOCKED, NOT RECOVERED.
- Dialogue tested: “Adrian Vale. Signature required.”
- MOSS: official OpenMOSS ONNX CPU runtime, source commit `dc75ef90620157bc73cd2950614c79b4eba3ee01`; 48 kHz stereo PCM16 WAV generated.
- Video: 8 Pillow-created illustrative stills, burned subtitle, MOSS audio and FFmpeg. **TEMP VIDEO — NOT AI-GENERATED VIDEO.**
- Duration: 10.000 seconds, 1920×1080, 30 fps, H.264/AAC.
- MP4 SHA-256: `4793d2074ff962f1539df3921e0753feb97ed8683b8ea0fa54766319395f35ae`.
- WAV SHA-256: `0bbd1adfc369d42619763ca3ead3de8594c2aa715a4186b38fb40dfc22bb29ec`.
- Actual elapsed time: 18.496 seconds = 0.308 minutes.
- Requested ×9 estimate: 2.774 minutes. **Not a valid episode forecast** because this pilot is 10 seconds, not the planned 2-minute clip.
- Technical checks: output exists, 1080p, 30fps, audio 48 kHz stereo; final reveal frame visually rechecked and six wells/card are inside frame.
- Watermark scan: NOT RUN. Human review: PENDING. Monetization: NOT ASSESSED. Publish gate: CLOSED.

## Wan2.1 1.3B split attempt
The parallel hosted-runner probe completed, but found no CUDA GPU and no configured no-cost remote GPU endpoint. Status: `HOLD_NO_GPU_WORKER_OR_ENDPOINT`. No Wan2.1 AI video was generated. See `output/s1e01/wan21-split-probe.json`.

## Remaining work
1. Extend Clip 01 from the 10-second technical pilot to its planned 2-minute narrative segment.
2. Run Wan2.1 1.3B split generation when a no-cost GPU worker is actually available; do not label stills as AI video.
3. Run watermark scan, full visual/audio QC and human review.
4. Complete monetization/copyright assessment before any publishing.
5. Create a GitHub Release only when the full intended Clip 01 deliverable is approved. No release is claimed for this pilot.

No main-branch changes and no merge were performed.
