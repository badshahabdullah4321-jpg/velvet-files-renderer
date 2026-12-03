# Batch 1 dialogue verification — 2026-12-03

Repository: `badshahabdullah4321-jpg/velvet-files-renderer`
Branch: `production/s1e01-draft-clips`

Source commit containing the existing dialogue files: `e6d58375d635d4f7504d4ec85767246904ddd324`
Commit message: `scripts: add 70 Season 1 clip dialogue drafts and 72-clip register`

Word counts below count all whitespace-separated word tokens in each complete file (scene heading, status/scene metadata, dialogue, and continuity notes). This is a file-length check, not a script-quality or canon approval.

| File | Words | Assessment |
|---|---:|---|
| scripts/s1e01/clip-03-dialogue.txt | 508 | NEEDS POLISH — exceeds 350 |
| scripts/s1e01/clip-04-dialogue.txt | 230 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e01/clip-05-dialogue.txt | 234 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e01/clip-06-dialogue.txt | 230 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e01/clip-07-dialogue.txt | 230 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e01/clip-08-dialogue.txt | 232 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e01/clip-09-dialogue.txt | 232 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e02/clip-01-dialogue.txt | 236 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e02/clip-02-dialogue.txt | 232 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e02/clip-03-dialogue.txt | 230 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e02/clip-04-dialogue.txt | 234 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e02/clip-05-dialogue.txt | 226 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e02/clip-06-dialogue.txt | 232 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e02/clip-07-dialogue.txt | 230 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e02/clip-08-dialogue.txt | 236 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |
| scripts/s1e02/clip-09-dialogue.txt | 234 | NEEDS POLISH — heading/title does not match requested locked clip title; file still labels itself a draft |

**Result:** 15/16 files are within the 200–350 word range; Clip 03 is 508 words. None of the 16 is marked POLISHED because the existing file metadata still identifies them as draft and the requested clip-title alignment is not met. Do not treat file presence or word count as approval.

**Run 47119611372:** FAILED at dialogue validation. The workflow explicitly enforces 250–300 words for the extracted Clip 03 spoken text and exits with `DIALOGUE_WORD_COUNT_OUT_OF_RANGE`; render step was skipped. No MP4 was produced by this run.
