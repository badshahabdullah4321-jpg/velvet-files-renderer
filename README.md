# THE VELVET FILES — THE BLACK INDEX

Repository for the AI-produced YouTube show **THE BLACK INDEX** on channel **THE VELVET FILES**.

## Production status definitions

- **Production STARTED = Code Phase verified:** GitHub Actions passes structural checks for notebook JSON, the 9-clip tracker, prompt slots and S1E01 episode configuration.
- **GPU Phase:** separate execution phase. A green code-verification workflow does not claim that a GPU job ran, a clip rendered, or an episode completed.
- **Dropbox:** optional delivery destination; never a prerequisite for code verification or production STARTED.
- **Colab:** not required for code-phase verification. No browser session is used by GitHub Actions.
- **Publishing:** remains blocked until explicit user approval and all quality/rights checks pass.

## Current production assets

- [Production status](tracking/production_status.json)
- [GitHub Actions code-phase verification](.github/workflows/production-code-phase.yml)
- [Offline validator](scripts/validate_production_code.py)
- [S1E01 GPU POC notebook](notebooks/s1e01_gpu_autoswitch_poc.ipynb)
- [S1E01 prompt pack](prompts/s1e01_9clip_parallel_prompt_pack.md)
- [S1E01 clip tracker](tracking/s1e01_9clip_tracker.csv)
- [S1E01 episode configuration](config/season1/episodes.json)

## Safety and evidence rules

A structural CI pass verifies repository inputs only. It is not proof of GPU availability, successful model loading, genuine-motion output, final 1080p detail, commercial rights, watermark clearance, final QC, or a finished episode. Never mark GPU execution or episode completion without run artifacts and verifiable receipts.
