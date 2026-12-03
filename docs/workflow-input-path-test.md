# Season 1 workflow input-path test

- Date: 2026-12-03
- Branch: `production/s1e01-draft-clips`
- Workflow file: `.github/workflows/season1-production.yml`
- Test source: `scripts/s1e01/clip-03-dialogue.txt`
- Expected staging path: `output/s1e01/clip-03/script.md`
- Workflow mapping present: YES
- Clip 03 source file found: YES
- Dialogue section found: YES
- Speaker dialogue turns extracted by workflow parser: 11
- Test result: **PASS — workflow input path and parser can read Clip 03**

## Scope and limitation

This is a deterministic source/parser test against the exact Clip 03 file and the updated workflow mapping. It does not execute a GitHub Actions run, download MOSS, generate audio, render video, or trigger the full Season 1 workflow. The production workflow remains `workflow_dispatch` only.
