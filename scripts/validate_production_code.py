#!/usr/bin/env python3
"""Offline structural validation for THE VELVET FILES production code phase."""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors = []

def fail(message):
    errors.append(message)

notebook_path = ROOT / "notebooks/s1e01_gpu_autoswitch_poc.ipynb"
try:
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    if notebook.get("nbformat") != 4:
        fail("Notebook must use nbformat 4.")
    cells = notebook.get("cells")
    if not isinstance(cells, list) or not cells:
        fail("Notebook must contain a non-empty cells array.")
    else:
        code_cells = [c for c in cells if c.get("cell_type") == "code"]
        if not code_cells:
            fail("Notebook must contain at least one code cell.")
        for index, cell in enumerate(cells):
            if cell.get("cell_type") not in {"code", "markdown", "raw"}:
                fail(f"Notebook cell {index} has an unsupported cell_type.")
            if not isinstance(cell.get("source"), (str, list)):
                fail(f"Notebook cell {index} has invalid source.")
            if cell.get("cell_type") == "code" and cell.get("outputs") is None:
                fail(f"Notebook code cell {index} is missing outputs.")
except Exception as exc:
    fail(f"Notebook JSON validation failed: {exc}")

tracker_path = ROOT / "tracking/s1e01_9clip_tracker.csv"
required_columns = {
    "clip_id", "show", "season", "episode", "status", "release_eligibility",
    "commercial_rights_review", "human_review", "output_path", "sha256"
}
try:
    with tracker_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        columns = set(reader.fieldnames or [])
        missing = required_columns - columns
        if missing:
            fail("Tracker missing columns: " + ", ".join(sorted(missing)))
        rows = list(reader)
    ids = [row.get("clip_id", "") for row in rows]
    expected = [f"S1E01-C{i:02d}" for i in range(1, 10)]
    if len(rows) != 9:
        fail(f"Tracker must contain exactly 9 clip rows; found {len(rows)}.")
    if sorted(ids) != expected:
        fail("Tracker must contain each unique clip ID S1E01-C01 through C09.")
    if len(set(ids)) != len(ids):
        fail("Tracker contains duplicate clip IDs.")
    for row in rows:
        if row.get("show") != "THE BLACK INDEX" or row.get("season") != "1" or row.get("episode") != "1":
            fail(f"Incorrect show/season/episode metadata for {row.get('clip_id')}.")
except Exception as exc:
    fail(f"Tracker CSV validation failed: {exc}")

prompt_path = ROOT / "prompts/s1e01_9clip_parallel_prompt_pack.md"
try:
    prompt = prompt_path.read_text(encoding="utf-8")
    for number in range(1, 10):
        if not re.search(rf"(?im)^\s*(?:##|###)\s+Clip\s+0?{number}\b", prompt):
            fail(f"Prompt pack missing Clip {number:02d} section.")
    if "Clip 01" not in prompt or "approved-facts-only" not in prompt:
        fail("Clip 01 approved-facts-only prompt is missing.")
    for number in range(2, 7):
        section = re.search(rf"(?is)###?\s+Clip\s+0?{number}\b(.*?)(?=###?\s+Clip\s+0?[1-9]\b|\Z)", prompt)
        if not section or "MISSING" not in section.group(1):
            fail(f"Clip {number:02d} must remain explicitly unprompted until source approval.")
    for number in range(7, 10):
        if not re.search(rf"(?is)Clip\s+0?{number}.*?(?:TEST ONLY|NOT FOR PUBLISH)", prompt):
            fail(f"Clip {number:02d} must remain marked test-only/not-for-publish.")
except Exception as exc:
    fail(f"Prompt pack validation failed: {exc}")

episodes_path = ROOT / "config/season1/episodes.json"
try:
    episodes = json.loads(episodes_path.read_text(encoding="utf-8"))
    s1e01 = episodes.get("episodes", {}).get("S1E01", {})
    if s1e01.get("status") != "USER_APPROVED" or s1e01.get("clip_count") != 9:
        fail("S1E01 episode configuration must remain user-approved with 9 clips.")
except Exception as exc:
    fail(f"Episode configuration validation failed: {exc}")

if errors:
    print("CODE PHASE VERIFICATION: FAIL")
    for error in errors:
        print(f"::error::{error}")
    sys.exit(1)

print("CODE PHASE VERIFICATION: PASS")
print("Notebook JSON: valid (structural checks)")
print("Tracker: 9 unique clip slots with required fields")
print("Prompt pack: Clip 01 prompt present; Clips 02-06 held for source; Clips 07-09 test-only")
print("Episode config: S1E01 user-approved, 9 clips")
print("GPU execution: NOT RUN by this workflow")
print("Dropbox: OPTIONAL; not part of code-phase verification")
