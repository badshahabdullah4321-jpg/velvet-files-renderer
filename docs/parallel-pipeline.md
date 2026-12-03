# S1E01 Parallel Factory Pipeline

## Scope and safety locks

- This production branch is `production/s1e01-draft-clips` only.
- Process S1E01 only. Do not enqueue, generate, synthesize, assemble, or publish S1E02-S1E08 until the user reviews S1E01 and approves the next step.
- Never write to `main`; never merge.
- Keep X-14, R-7, H-06, and Peter Hales continuity references locked to the canonical story definitions. Metadata records the keys; it must not redefine canon.

## Intended queue graph (word diagram)

`Dialogue Queue -> Audio Queue -> Alignment/QC Queue -> Enhance Queue -> Assembly Queue -> Episode Final QC -> Delivery Queue`

Each clip is an independently identified work item. As soon as a stage finishes a clip, it publishes that clip's artifact and receipt to the next queue; it does not wait for all clips in the episode. Workers claim the next ready item atomically. A worker with no ready item waits on its own queue; it must not steal an item from a later stage or process a clip whose prerequisite artifact is missing.

A failed clip is marked `NEEDS_FIX`, copied to the fix queue with its error and stage receipt, and does not block unrelated clips. The failed clip is not eligible for assembly. Assembly for S1E01 waits until all nine clip IDs have valid metadata and QC PASS. No later episode is part of this queue in the current user-approved scope.

## Worker responsibilities

1. **Dialogue worker** — validates the authored S1E01 clip script, exact clip ID, title, word-count requirement, cast, and continuity keys; emits immutable dialogue input and source hash.
2. **Audio worker (MOSS)** — consumes only the matching dialogue artifact; emits 48 kHz audio, model/license evidence, and SHA-256 receipt.
3. **Alignment/QC worker** — aligns subtitles against that exact audio and script; records objective technical checks. Any failed check sends only that clip to `NEEDS_FIX`.
4. **Enhance worker** — consumes only a QC-eligible clip; creates the agreed draft resolution and records source/output hashes and enhancement settings. Do not call still-image slides genuine AI motion footage.
5. **Assembly worker** — accepts only the nine S1E01 clip IDs, checks metadata and order, and joins only clips whose QC status is PASS.
6. **Episode Final QC** — independently checks audio/video/subtitle integrity, duration, resolution, rights evidence, and watermark evidence. HOLD means no delivery.
7. **Delivery worker** — only delivers an episode with Final QC PASS. Dropbox is preferred when the configured credential is available; otherwise a GitHub Release asset is allowed. No YouTube publication is implied.

## Required clip metadata

Each clip must emit `output/s1e01/clip-0Y/metadata.json` with:

- `episode_id`, `clip_id`, `clip_order`
- `episode_title`, `clip_title`, `story_arc`
- `characters_in_clip`
- `continuity_keys` (X-14, R-7, H-06, Peter Hales)
- `previous_clip_id`, `next_clip_id`
- `duration_seconds`, `sha256`, `qc_status`

The metadata must be written from the source script and verified artifact receipts, not guessed. Unknown values stay explicitly null or `NOT_VERIFIED`.

## Mandatory assembly validation

Before concatenation, reject the set unless:

- all nine records have `episode_id == S1E01`;
- clip IDs are exactly `S1E01-Clip-01` through `S1E01-Clip-09`;
- clip order is exactly 1 through 9;
- story arc is consistent with the S1E01 story;
- continuity keys include all four locked references;
- every clip has `qc_status == PASS`, a real file, measured duration, and matching SHA-256.

A wrong episode is rejected with the exact error `Wrong episode clip`. Record each check and result in `docs/assembly-validation.md`. A failed clip is routed to fix; it is never silently omitted or substituted.

## Implementation status (honest)

This document is the pipeline contract, not proof that the workers are deployed. The current `pipeline/season1_factory.py` still processes clips sequentially and stops at the first failed clip; it does not yet implement these queues, concurrent stage workers, per-clip metadata, or the assembly validation gate. Do not report “parallel line running” or “no tool sat idle” until those runtime behaviors are implemented and evidenced by a successful run.