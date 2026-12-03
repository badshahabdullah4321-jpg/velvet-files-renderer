# Clip 01 Watermark Scan — HOLD

**Clip:** S1E01 Clip 01  
**Source:** Step 6 artifact 15721047278, file `output/s1e01/clip-01/clip01.mp4`  
**Inspected:** 2026-12-03 UTC  
**Overall status: HOLD — corrected render not verified**

## File and visual inspection evidence
- Artifact MP4 SHA-256: `26feda18edf8beaca23d61d80cd81ecd3ab76815a5ceab14d87d45edb1428c41`
- File size: 5,381,118 bytes
- Duration: 136.733333 seconds
- Video: 1920×1080, 30 fps; audio: 48 kHz stereo
- Extracted and visually reviewed a full-duration 1-frame-per-second contact sheet (137 sampled frames), plus a 10-second overview.
- No visible brand logo or persistent watermark was apparent in the sampled frames/corners.

## Important correction
The Step 6 log shows the attempted corrected render failed with `ModuleNotFoundError: No module named 'PIL'`. The artifact MP4's video receipt timestamp predates that failed render. Therefore the artifact contains the earlier MP4, not a verified newly re-rendered/alignment-corrected MP4.

## Scan disposition
- Visible-logo / watermark check on the artifact MP4 sample: **NO VISIBLE WATERMARK FOUND**.
- Exhaustive frame-by-frame unknown-logo detection: NOT VERIFIED.
- Corrected MP4 watermark clearance: **HOLD** pending successful corrected render and a fresh scan.

Do not describe the corrected Clip 01 as watermark-free or publish-approved. A visual sample is not legal clearance or a guarantee against every possible watermark.
