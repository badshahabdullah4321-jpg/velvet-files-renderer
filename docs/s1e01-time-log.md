# S1E01 production time log

**Episode target:** 15–20 minutes  
**Working segmentation:** 9 clips × 2:00 = 18:00 target finished runtime  
**Timing policy:** Record wall-clock generation/finishing time per clip only from actual execution receipts. Never infer render time from planning or repository commits.

| Clip | Target media runtime | Script prep | TTS generation | Video generation | Finish / subtitles / mix | QC | Actual elapsed | Status |
|---|---:|---|---|---|---|---|---|---|
| C01 The Delivery | 02:00 | Draft staged; elapsed not instrumented | NOT RUN | NOT RUN | Provisional SRT only; NOT RUN | NOT RUN | NOT MEASURED | DRAFT-NEEDS-FIX |
| C02 The Provenance Call | 02:00 | NOT STARTED | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| C03 The Six Wells | 02:00 | NOT STARTED | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| C04 The Record | 02:00 | NOT STARTED | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| C05 The Route | 02:00 | NOT STARTED | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| C06 The Watch | 02:00 | NOT STARTED | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| C07 The Trace | 02:00 | NOT STARTED | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| C08 The Sealed Record | 02:00 | NOT STARTED | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |
| C09 The Caller | 02:00 | NOT STARTED | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT MEASURED | NOT STARTED |

## Current measurements
- Actual Clip 1 production/render time: **NOT MEASURED**. No TTS/video render runtime was executed in the available environment.
- Estimated finished episode runtime: **18:00** (9 × 2:00 narrative target); this is a content-runtime estimate, not a production-time estimate.
- Total episode wall-clock production time: **UNKNOWN** until at least one full clip generation/finishing run is instrumented.
- No synthetic zero-minute or guessed render duration is recorded as a measurement.

## Timing instrumentation required on every run
Capture UTC start/end timestamps and monotonic elapsed seconds separately for script, TTS, video, finishing, subtitles, mixing and QC. Store the execution receipt next to each clip. If a stage did not run, write `NOT_RUN`, not zero.
