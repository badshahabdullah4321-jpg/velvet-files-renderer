# S1E01 production time log

**Episode target:** 15–20 minutes
**Working segmentation:** 9 clips × 2:00 = 18:00 target finished runtime
**Timing policy:** Record wall-clock generation/finishing time per clip only from actual execution receipts. Never infer render time from planning or repository commits.

| Clip | Target media runtime | TTS generation | Video generation | Finish / subtitles / mix | QC | Actual elapsed | Status |
|---|---:|---|---|---|---|---|---|
| Clip 01 — The Delivery | 02:00 | NOT RUN in this production attempt | NOT RUN | NOT RUN; provisional SRT only | NOT RUN | NOT MEASURED | DRAFT-NEEDS-FIX |
| Clip 02 — The Provenance Call | 02:00 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| Clip 03 — The Six Wells | 02:00 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| Clip 04 — The Record | 02:00 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| Clip 05 — The Route | 02:00 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| Clip 06 — The Watch | 02:00 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| Clip 07 — The Trace | 02:00 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| Clip 08 — The Sealed Record | 02:00 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| Clip 09 — The Caller | 02:00 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |

## Current measurements
- Clip 01 production timer: **NOT STARTED**. The requested `pipeline/tts_moss.py` entry point is absent from the branch, and no Clip 01 media worker was available to execute. No elapsed time is fabricated.
- Actual Clip 01 production/render time: **NOT MEASURED**.
- Episode production-time estimate: **UNKNOWN**. Required formula: actual Clip 01 elapsed time × 9, once a real Clip 01 run has completed.
- Estimated finished episode runtime: **18:00** (9 × 2:00 narrative target); this is content runtime, not production time.
- Total episode wall-clock production time: **UNKNOWN** until at least one full clip generation/finishing run is instrumented.

## Timing instrumentation required on every run
Capture UTC start/end timestamps and monotonic elapsed seconds separately for script, TTS, video, finishing, subtitles, mixing and QC. Store the execution receipt next to each clip. If a stage did not run, write `NOT_RUN`, not zero.
