# S1E01 clip production plan

**Status:** DRAFT production authorized; actual media render has not yet started in the available execution environment.
**Working target:** 9 × 2-minute clips = 18-minute episode.
**Delivery target:** 1920×1080, 16:9, 30 fps, H.264 + AAC.
**Audio target:** MOSS-TTS-Nano, 48 kHz stereo WAV.
**Excluded:** Kaggle, FLUX, paid generation, unapproved API credits.
**Canonical character roster:** C01–C16 (see `docs/canonical-roster-c01-c16.md`).

## Clip sequence
1. Clip 01 — The Delivery
2. Clip 02 — The Provenance Call
3. Clip 03 — The Six Wells
4. Clip 04 — The Record
5. Clip 05 — The Route
6. Clip 06 — The Watch
7. Clip 07 — The Trace
8. Clip 08 — The Sealed Record
9. Clip 09 — The Caller

This is a proposed 18-minute edit map, not an original recovered screenplay. Each clip must receive its own script, voice file, video source, subtitles aligned to actual audio, mixed output, QC record, SHA-256 and monetization receipt. Failed checks remain DRAFT-NEEDS-FIX and do not stop drafting the next clips.

## Clip 01 execution result — truthful status
- Script: EXISTING DRAFT PRESENT; source proposal text is not present in this branch for verification. See script header.
- Shot plan: STAGED, 11 shots.
- Subtitle file: PROVISIONAL TIME CODES ONLY; not aligned to generated dialogue audio.
- MOSS-TTS-Nano Clip 01 voice: NOT GENERATED in this run.
- AI video: NOT GENERATED in this run.
- Audio-only draft: NOT GENERATED.
- Stills-based temporary draft: NOT GENERATED.
- Finishing / mix: NOT RUN.
- Technical QC / watermark scan: NOT RUN.
- Monetization receipt: DRAFT-NEEDS-FIX; publish gate closed.
- MP4 at `output/s1e01/clip01.mp4`: NOT PRESENT / NOT VERIFIED.
- Release asset: NOT CREATED.

## Runtime blockers
The branch currently has no `pipeline/tts_moss.py`, no bundled model runtime/weights, and no configured execution worker exposed to this run. A prior generic MOSS CPU smoke-test receipt exists outside this branch, but it is not Clip 01 dialogue and is not reused as production audio. The owner-approved story proposal source file referenced by the earlier draft is also absent from this branch; the draft is therefore not verified against the proposal text.

## No false completion
No WAV, MP4, rendered subtitle timing, QC PASS, release asset, or Dropbox transfer is claimed until the corresponding file and receipt exist.
