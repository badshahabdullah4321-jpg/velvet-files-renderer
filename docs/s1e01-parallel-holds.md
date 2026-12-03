# Parallel workstreams — S1E01 draft production

Production start is authorized. The following holds remain independent workstreams and must not stop drafting or staging the next clips.

| Workstream | Latest truthful state | Next action | Can block draft writing? |
|---|---|---|---|
| Rights / remaining asset hashes | INCOMPLETE; source assets and exact snapshots need inventory and SHA-256 receipts | Hash each remaining model, weight, dependency, font, music/SFX and source asset; attach licence evidence | NO |
| Watermark / unknown-graphic detection | INCOMPLETE; no rendered clip to scan yet | Finish detector and run on every rendered frame plus final encoded clip | NO |
| Failover / live dispatch | NOT VERIFIED LIVE | Implement and exercise primary→fallback dispatch with a real harmless run receipt; no simulated PASS | NO |
| C09–C16 portraits | NOT GENERATED / NOT QC-APPROVED | Generate one at a time through an available no-cost runtime; retain individual files and hashes | NO |
| C09–C16 voice auditions | NOT GENERATED / NOT APPROVED | Produce one audition at a time after the approved TTS runtime and non-real-person voice setup are available | NO |
| S1E01 media runtime | NOT CONNECTED / NOT EXECUTED | Bring up the no-cost local/CPU TTS and video/finishing runtime; capture actual receipts | NO for drafting; YES for claiming a rendered clip |

## Constraints
- No Kaggle. No FLUX.
- No paid launch, billing enablement, card verification or credit purchase without explicit owner approval.
- No real-person voice cloning.
- No merge without explicit owner approval.
- Main branch stays untouched.
- A failed clip gate changes that clip to DRAFT-NEEDS-FIX; continue with the next clip.
- Never claim PASS without the artifact and verifiable receipt.
