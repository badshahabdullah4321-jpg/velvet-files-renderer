# S1E01 Assembly Validation Log

## Validation contract

The executable validator is `pipeline/factory_line.py::FactoryLine.validate_assembly_metadata`. The AssemblyWorker calls it only after the Enhance Queue closes.

Checks performed before concatenation:

1. All metadata records must identify `S1E01`; a mismatch raises the exact error `Wrong episode clip`.
2. Each clip ID must match its expected slot.
3. Story arc must be `X-14 sealed case file investigation`.
4. Continuity keys must include X-14, R-7, H-06, and Peter Hales.
5. Records are sorted by `clip_order`; the final order must be exactly 1–9.
6. Every clip must have `qc_status == PASS`, a real MP4, a measured duration, and a matching SHA-256.

## Current committed scaffold status

- Nine metadata JSON files exist for S1E01 Clip 01–09.
- They are scaffolds only: duration and SHA-256 are null and qc_status is NEEDS_FIX because no newly verified clip media is attached to these records yet.
- Assembly is therefore HOLD. No episode MP4 or release artifact is claimed.
- The next workflow_dispatch run writes the machine-readable result to `docs/assembly-validation.json`.

## Important quality disclosure

The current enhancement renderer uses Pillow-created illustrative stills plus MOSS narration. It is not genuine AI-generated motion footage. The factory therefore records technical clip QC separately and keeps episode Final QC at HOLD until genuine motion footage and an automated watermark scan are independently verified.
