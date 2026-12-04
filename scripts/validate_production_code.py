#!/usr/bin/env python3
"""Offline structural validation for THE VELVET FILES production code phase."""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors = []
def fail(message): errors.append(message)

# Notebook must be parseable nbformat 4 JSON with actual code cells.
try:
    nb = json.loads((ROOT / "notebooks/s1e01_gpu_autoswitch_poc.ipynb").read_text(encoding="utf-8"))
    if nb.get("nbformat") != 4: fail("Notebook must use nbformat 4.")
    cells = nb.get("cells")
    if not isinstance(cells, list) or not cells: fail("Notebook has no cells.")
    elif not any(cell.get("cell_type") == "code" for cell in cells): fail("Notebook has no code cells.")
    for i, cell in enumerate(cells or []):
        if cell.get("cell_type") not in {"code", "markdown", "raw"}: fail(f"Invalid notebook cell type at {i}.")
        if not isinstance(cell.get("source"), (str, list)): fail(f"Invalid notebook source at cell {i}.")
        if cell.get("cell_type") == "code" and "outputs" not in cell: fail(f"Missing outputs field at code cell {i}.")
except Exception as exc: fail(f"Notebook JSON validation failed: {exc}")

# Tracker must have nine unique clip slots and required evidence columns.
try:
    with (ROOT / "tracking/s1e01_9clip_tracker.csv").open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        required = {"clip_id","show","season","episode","status","release_eligibility","commercial_rights_review","human_review","output_path","sha256"}
        missing = required - set(reader.fieldnames or [])
        if missing: fail("Tracker missing columns: " + ", ".join(sorted(missing)))
        rows = list(reader)
    expected = [f"S1E01-C{i:02d}" for i in range(1,10)]
    ids = [row.get("clip_id","") for row in rows]
    if len(rows) != 9 or sorted(ids) != expected or len(set(ids)) != 9:
        fail("Tracker must contain exactly one each of S1E01-C01 through S1E01-C09.")
    for row in rows:
        if (row.get("show"), row.get("season"), row.get("episode")) != ("THE BLACK INDEX","1","1"):
            fail(f"Wrong show/season/episode metadata for {row.get('clip_id')}.")
except Exception as exc: fail(f"Tracker CSV validation failed: {exc}")

# Prompt pack: Clip 01 is defined; 02-06 are reserved/missing; 07-09 are test-only.
try:
    prompt = (ROOT / "prompts/s1e01_9clip_parallel_prompt_pack.md").read_text(encoding="utf-8")
    if not re.search(r"(?im)^## Clip 01\b", prompt): fail("Clip 01 heading is missing.")
    if "approved-facts-only" not in prompt: fail("Clip 01 approved-facts-only source label is missing.")
    start = prompt.find("Clips 02–06")
    end = prompt.find("Clips 07–09")
    if start < 0 or end < 0 or end <= start: fail("Grouped Clips 02–06 allocation section is missing.")
    else:
        grouped = prompt[start:end]
        for n in range(2,7):
            if not re.search(rf"(?m)^\|\s*0{n}\s*\|", grouped):
                fail(f"Clip {n:02d} allocation row is missing.")
        if "MISSING" not in grouped: fail("Clips 02–06 must remain marked MISSING until source shots are approved.")
    for n in range(7,10):
        if not re.search(rf"(?im)^### Clip 0{n}\b", prompt):
            fail(f"Clip {n:02d} heading is missing.")
    for n in range(7,10):
        section_start = prompt.find(f"### Clip {n:02d}")
        section_end = prompt.find("### Clip ", section_start + 1)
        section = prompt[section_start: section_end if section_end >= 0 else len(prompt)]
        if "TEST ONLY" not in section and "NOT FOR PUBLISH" not in section:
            fail(f"Clip {n:02d} must be marked TEST ONLY / NOT FOR PUBLISH.")
except Exception as exc: fail(f"Prompt pack validation failed: {exc}")

# Episode source-of-truth check.
try:
    episodes = json.loads((ROOT / "config/season1/episodes.json").read_text(encoding="utf-8"))
    s1e01 = episodes.get("episodes", {}).get("S1E01", {})
    if s1e01.get("status") != "USER_APPROVED" or s1e01.get("clip_count") != 9:
        fail("S1E01 must remain USER_APPROVED with 9 clip slots.")
except Exception as exc: fail(f"Episode configuration validation failed: {exc}")

if errors:
    print("CODE PHASE VERIFICATION: FAIL")
    for error in errors: print(f"::error::{error}")
    sys.exit(1)
print("CODE PHASE VERIFICATION: PASS")
print("Notebook JSON: valid (structural checks)")
print("Tracker: 9 unique clip slots with required fields")
print("Prompt pack: Clip 01 defined; Clips 02-06 reserved; Clips 07-09 test-only")
print("Episode config: S1E01 user-approved, 9 clips")
print("GPU execution: NOT RUN by this workflow")
print("Dropbox: OPTIONAL; not part of code-phase verification")
