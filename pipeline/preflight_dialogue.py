#!/usr/bin/env python3
"""Repair missing S1E01 Dialogue section headings without editing dialogue text."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path

TURN = re.compile(r"^\*\*([^*]+):\*\*\s*(.*?)\s*$")
NON_DIALOGUE_LABELS = {
    "status", "draft type", "target duration", "spoken dialogue word count",
    "scene", "cast", "scene beat", "draft scope", "production constraints",
}

def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def dialogue_bodies(text: str) -> list[str]:
    if "## Dialogue" in text:
        text = text.split("## Dialogue", 1)[1]
    bodies = []
    for line in text.splitlines():
        match = TURN.match(line.strip())
        if not match:
            continue
        speaker, body = match.group(1).strip(), match.group(2).strip()
        if speaker.lower() not in NON_DIALOGUE_LABELS and body:
            bodies.append(body)
    return bodies

def step9_word_count(text: str) -> int:
    return sum(len(re.findall(r"[\w’'-]+", body)) for body in dialogue_bodies(text))

def repair_text(raw: str) -> tuple[str, bool]:
    if "## Dialogue" in raw:
        return raw, False
    lines = raw.splitlines(keepends=True)
    for index, line in enumerate(lines):
        match = TURN.match(line.rstrip("\r\n"))
        if match and match.group(1).strip().lower() not in NON_DIALOGUE_LABELS:
            newline = "\r\n" if line.endswith("\r\n") else "\n"
            lines.insert(index, "## Dialogue" + newline + newline)
            return "".join(lines), True
    raise ValueError("NO_SPOKEN_DIALOGUE_HEADING_OR_TURN_FOUND")

def repair_episode(root: Path, log_path: Path) -> dict:
    entries = []
    for number in range(1, 10):
        path = root / f"scripts/s1e01/clip-{number:02d}-dialogue.txt"
        before = path.read_text(encoding="utf-8")
        before_words = step9_word_count(before)
        after, changed = repair_text(before)
        after_words = step9_word_count(after)
        if before_words != after_words:
            raise RuntimeError(f"DIALOGUE_WORDS_CHANGED:{path}:{before_words}:{after_words}")
        if changed:
            path.write_text(after, encoding="utf-8", newline="")
        entries.append({
            "clip": number, "path": str(path), "repaired": changed,
            "spoken_words_before": before_words, "spoken_words_after": after_words,
            "words_unchanged": before_words == after_words,
            "sha256_before": sha(before), "sha256_after": sha(after),
        })
    result = {
        "status": "PASS",
        "episode": "S1E01",
        "files_checked": len(entries),
        "files_repaired": sum(1 for x in entries if x["repaired"]),
        "dialogue_words_changed": False,
        "entries": entries,
    }
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "files_checked": 9,
                      "files_repaired": result["files_repaired"],
                      "dialogue_words_changed": False}, sort_keys=True))
    return result

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episode", default="S1E01", choices=["S1E01"])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--log", type=Path, default=Path("docs/preflight-dialogue-repair.json"))
    args = parser.parse_args()
    repair_episode(args.root, args.log)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
