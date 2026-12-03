# Step 4 — Clip 01 voice fix log

Date: 2026-12-03  
Branch: `production/s1e01-draft-clips`  
Scope: Step 4 only. Main untouched. No merge. No fake WAV.

## Dialogue source audit

- Source file: `docs/s1e01-proposal-source.md`
- Existing clip script: `output/s1e01/clip-01/script.md`
- Existing speaker-labelled dialogue: **63 words** (9 speaker lines).
- Required target: **277 words**.
- Result: **NOT FIXED — 63 → 277: NO**.

The proposal's S01E01 Act I section supplies plot beats and character actions, not a 277-word dialogue passage. Expanding those beats into 277 spoken words would require authoring dialogue that is not present in the proposal. Because the instruction explicitly prohibits invention, this task does not fabricate lines or relabel them as source-derived. The script remains unchanged.

## Workflow change

`.github/workflows/moss-tts-step1.yml` is changed to extract speaker-labelled dialogue from the Clip 01 script, record the measured word count, and stop before dependency/model download or inference unless the count is exactly 277. When the gate passes, it will synthesize the extracted dialogue with MOSS-TTS-Nano, verify the WAV header, compute SHA256 and write a receipt. It does not use a test sentence or the unsupported `--receipt` CLI argument.

Because the current file has 63 words, the next workflow run is expected to stop at the word-count gate. It must not produce or claim a production WAV.

## Current voice evidence

- Clip 01 real WAV: **NO**
- SHA256: **NOT AVAILABLE**
- Receipt JSON: **NOT AVAILABLE**
- GitHub production Run ID: recorded after the branch push/run is observed.

## Google Flow Tool E

See `docs/google-flow-evaluation.md`. Cyprus is on Google's supported-region list. Test generation was not executed; credits used: 0. Monetization clearance: NO.
