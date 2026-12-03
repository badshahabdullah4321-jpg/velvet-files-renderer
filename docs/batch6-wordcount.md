# Batch 6 — S1E06 dialogue and artifact audit

- Repository: `badshahabdullah4321-jpg/velvet-files-renderer`
- Branch: `production/s1e01-draft-clips`
- Audited source commit: `e65c91414c34d86e3d5809035c06eb7f579afa10`
- Episode: **S1E06 — The Cost of Silence**
- Scope: all 9 dialogue source files, plus tracked output-artifact presence.
- Counting rule: the factory parser counts words in bold speaker turns between `## Dialogue` and the next section.

## Clip-level results

| Clip | Source file | Parser tokens | Count meaning | Assessment |
|---:|---|---:|---|---|
| 01 | `scripts/s1e06/clip-01-dialogue.txt` | 114 | Pipeline-style extracted token count (includes non-spoken scene-beat line; true spoken count is lower) | FAIL — parser count below 250; opening scene-beat is incorrectly labelled as dialogue |
| 02 | `scripts/s1e06/clip-02-dialogue.txt` | 113 | Pipeline-style extracted token count (includes non-spoken scene-beat line; true spoken count is lower) | FAIL — parser count below 250; opening scene-beat is incorrectly labelled as dialogue |
| 03 | `scripts/s1e06/clip-03-dialogue.txt` | 115 | Pipeline-style extracted token count (includes non-spoken scene-beat line; true spoken count is lower) | FAIL — parser count below 250; opening scene-beat is incorrectly labelled as dialogue |
| 04 | `scripts/s1e06/clip-04-dialogue.txt` | 113 | Pipeline-style extracted token count (includes non-spoken scene-beat line; true spoken count is lower) | FAIL — parser count below 250; opening scene-beat is incorrectly labelled as dialogue |
| 05 | `scripts/s1e06/clip-05-dialogue.txt` | 111 | Pipeline-style extracted token count (includes non-spoken scene-beat line; true spoken count is lower) | FAIL — parser count below 250; opening scene-beat is incorrectly labelled as dialogue |
| 06 | `scripts/s1e06/clip-06-dialogue.txt` | 115 | Pipeline-style extracted token count (includes non-spoken scene-beat line; true spoken count is lower) | FAIL — parser count below 250; opening scene-beat is incorrectly labelled as dialogue |
| 07 | `scripts/s1e06/clip-07-dialogue.txt` | 113 | Pipeline-style extracted token count (includes non-spoken scene-beat line; true spoken count is lower) | FAIL — parser count below 250; opening scene-beat is incorrectly labelled as dialogue |
| 08 | `scripts/s1e06/clip-08-dialogue.txt` | 111 | Pipeline-style extracted token count (includes non-spoken scene-beat line; true spoken count is lower) | FAIL — parser count below 250; opening scene-beat is incorrectly labelled as dialogue |
| 09 | `scripts/s1e06/clip-09-dialogue.txt` | 112 | Pipeline-style extracted token count (includes non-spoken scene-beat line; true spoken count is lower) | FAIL — parser count below 250; opening scene-beat is incorrectly labelled as dialogue |

## Episode result

- Dialogue files found: **9/9**
- Previously verified PASS: **0/9**
- Not eligible for PASS: **9/9**
- Important parser defect: for the failed drafts, the first bold-speaker turn repeats the scene beat as if it were spoken dialogue. The parser token total therefore overstates actual speech. These values must not be reported as true spoken-word counts.
- Required target: **250–300 actual spoken words per clip**.
- Artifact evidence: No `output/s1eXX/` production artifacts were present in the audited branch tree.
- Final episode status: **NOT COMPLETE / NOT FINAL-QC-PASS**.
- Publishing approval: **NOT GRANTED**.

## Audit conclusion

This report reflects the source files and tracked artifact tree at `e65c91414c34d86e3d5809035c06eb7f579afa10`. File presence, parser token totals, and metadata do not establish rendered-media completion, human review, watermark clearance, or episode approval. No missing MP4, QC receipt, or approval has been inferred.
