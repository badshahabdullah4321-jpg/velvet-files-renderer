# S1E01 Dialogue Heading Validation — Run #12 trigger

Repository: badshahabdullah4321-jpg/velvet-files-renderer
Branch: production/s1e01-draft-clips
Validation: exact Step 9 parser rule — require ## Dialogue, then count words from bold speaker turns using [\w’'-]+.
Repair: inserted ## Dialogue immediately before Clip 03's first spoken turn. No spoken dialogue text changed.

| Clip | Spoken words | Heading | Result |
|---:|---:|:---:|:---:|
| 01 | 277 | YES | PASS |
| 02 | 277 | YES | PASS |
| 03 | 270 | YES | PASS |
| 04 | 266 | YES | PASS |
| 05 | 269 | YES | PASS |
| 06 | 261 | YES | PASS |
| 07 | 252 | YES | PASS |
| 08 | 256 | YES | PASS |
| 09 | 250 | YES | PASS |

Result: 9/9 PASS. Clip 03 remains 270 spoken words.
Dialogue was not rewritten. Main branch was not targeted. This log records pre-push local validation only; GitHub Actions Run #12 remains the authoritative CI check.
