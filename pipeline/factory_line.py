#!/usr/bin/env python3
"""Real threaded, queue-driven S1E01 factory line.

Each stage has its own queue and worker thread. Failed clips go to a durable
fix queue while unrelated clips continue. Assembly is gated by nine metadata
records and verified clip artifacts. This renderer currently makes illustrated
stills, not genuine AI motion footage; final delivery therefore remains HOLD.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import queue
import re
import subprocess
import threading
import time
from pathlib import Path
from typing import Any

from pipeline.season1_factory import (
    LOCKED, edge_score, probe, render, run, sha, spoken_turns, word_count,
    write_alignment_source, validate_video,
)
from pipeline.video_gen import make_stills

EPISODE_ID = "S1E01"
EPISODE_TITLE = "The Velvet Files — The Velvet Box"
STORY_ARC = "X-14 sealed case file investigation"
CLIPS = {
    1: "The Delivery",
    2: "The Missing Index",
    3: "The Courier's Second Receipt",
    4: "The Intake Ledger",
    5: "Two Signatures",
    6: "The Blank Interval",
    7: "A Clerk's Correction",
    8: "The Reconciliation Scan",
    9: "The Name at the Door",
}
CHARACTER_NAMES = (
    "Adrian Vale", "Isabella Rourke", "Marco Venn", "Nadia Chen",
    "Elias Ward", "Felix Cross", "Victor Sable", "Peter Hales",
)

STOP = object()


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def assembly_is_valid(assembly_records: list[dict[str, Any]]) -> bool:
    """True only when the assembly validator produced a real, hash-matching MP4."""
    if len(assembly_records) != 1:
        return False
    record = assembly_records[0]
    result = record.get("episode_result", {})
    episode_value = result.get("episode_mp4")
    if record.get("validation") != "PASS_METADATA; FINAL_QC_HOLD" or not episode_value:
        return False
    episode_path = Path(episode_value)
    return bool(
        episode_path.is_file()
        and result.get("sha256")
        and digest(episode_path) == result.get("sha256")
    )


def clip_paths(number: int) -> dict[str, Path]:
    episode_slug = EPISODE_ID.lower()
    root = Path("output") / episode_slug / f"clip-{number:02d}"
    return {
        "root": root,
        "source": Path("scripts") / episode_slug / f"clip-{number:02d}-dialogue.txt",
        "metadata": root / "metadata.json",
        "dialogue": root / "dialogue.txt",
        "alignment_source": root / "alignment-source.md",
        "wav": root / f"clip-{number:02d}.wav",
        "tts_receipt": root / "moss-tts-receipt.json",
        "mixed": root / f"clip-{number:02d}-mixed.wav",
        "srt": root / f"clip-{number:02d}-aligned.srt",
        "alignment_receipt": root / "subtitle-alignment.json",
        "mp4": root / f"clip-{number:02d}-720p-enhanced.mp4",
        "clip_receipt": root / "clip-qc-receipt.json",
    }


def episode_title() -> str:
    if EPISODE_ID == "S1E01":
        return EPISODE_TITLE
    return f"The Velvet Files — Season 1 Episode {int(EPISODE_ID[-2:]):02d}"


def clip_title(number: int) -> str:
    return CLIPS[number] if EPISODE_ID == "S1E01" else f"Clip {number:02d}"


def cast_from_source(source: Path) -> list[str]:
    if not source.is_file():
        return []
    raw = source.read_text(encoding="utf-8")
    match = re.search(r"^\*\*Cast:\*\*\s*(.+)$", raw, re.M)
    if match:
        return [x.strip() for x in re.split(r",\s*", match.group(1)) if x.strip()]
    found = set()
    for name in CHARACTER_NAMES:
        if name.casefold() in raw.casefold():
            found.add(name)
    return sorted(found)


def write_metadata(number: int, *, qc_status: str = "NEEDS_FIX",
                   duration: float | None = None, file_sha: str | None = None,
                   error: str | None = None) -> dict[str, Any]:
    p = clip_paths(number)
    p["root"].mkdir(parents=True, exist_ok=True)
    metadata = {
        "episode_id": EPISODE_ID,
        "clip_id": f"{EPISODE_ID}-Clip-{number:02d}",
        "clip_order": number,
        "episode_title": episode_title(),
        "clip_title": clip_title(number),
        "story_arc": STORY_ARC,
        "characters_in_clip": cast_from_source(p["source"]),
        "continuity_keys": list(LOCKED),
        "previous_clip_id": f"{EPISODE_ID}-Clip-{number-1:02d}" if number > 1 else None,
        "next_clip_id": f"{EPISODE_ID}-Clip-{number+1:02d}" if number < 9 else None,
        "duration_seconds": duration,
        "sha256": file_sha,
        "qc_status": qc_status,
    }
    if error:
        metadata["error"] = error
    p["metadata"].write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


class FactoryLine:
    def __init__(self, align_python: str, moss_python: str, resolution: str = "720p"):
        self.dialogue_queue: queue.Queue = queue.Queue()
        self.audio_queue: queue.Queue = queue.Queue()
        self.qc_queue: queue.Queue = queue.Queue()
        self.enhance_queue: queue.Queue = queue.Queue()
        self.assembly_queue: queue.Queue = queue.Queue()
        self.fix_queue: queue.Queue = queue.Queue()
        self.align_python = align_python
        self.moss_python = moss_python
        self.resolution = resolution
        self.metrics: dict[str, dict[str, float]] = {
            name: {"busy_seconds": 0.0, "queue_wait_seconds": 0.0, "items": 0}
            for name in ("dialogue", "audio", "qc", "enhance", "assembly", "fix")
        }
        self.errors: list[dict[str, Any]] = []
        self.assembled: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        self.fix_done = threading.Event()
        self.fix_log: list[dict[str, Any]] = []

    def record_busy(self, stage: str, started: float) -> None:
        with self._lock:
            self.metrics[stage]["busy_seconds"] += time.monotonic() - started
            self.metrics[stage]["items"] += 1

    def record_wait(self, stage: str, started: float) -> None:
        with self._lock:
            self.metrics[stage]["queue_wait_seconds"] += time.monotonic() - started

    def fail(self, stage: str, number: int, exc: Exception) -> None:
        message = f"{type(exc).__name__}: {exc}"
        write_metadata(number, qc_status="NEEDS_FIX", error=f"{stage}: {message}")
        item = {"episode_id": EPISODE_ID, "clip_id": f"{EPISODE_ID}-Clip-{number:02d}",
                "clip_order": number, "failed_stage": stage, "error": message}
        self.fix_queue.put(item)
        with self._lock:
            self.errors.append(item)

    def dialogue_worker(self) -> None:
        while True:
            wait = time.monotonic()
            item = self.dialogue_queue.get()
            self.record_wait("dialogue", wait)
            try:
                if item is STOP:
                    self.audio_queue.put(STOP)
                    return
                started = time.monotonic()
                n = item
                p = clip_paths(n)
                if not p["source"].is_file():
                    raise FileNotFoundError(f"Missing dialogue: {p['source']}")
                turns = spoken_turns(p["source"])
                count = word_count(turns)
                if not 250 <= count <= 300:
                    raise ValueError(f"spoken word count {count}; required 250-300")
                p["root"].mkdir(parents=True, exist_ok=True)
                p["dialogue"].write_text("\n".join(text for _, text in turns) + "\n", encoding="utf-8")
                write_alignment_source(turns, p["alignment_source"])
                write_metadata(n, qc_status="IN_PROGRESS")
                self.audio_queue.put({"clip": n, "word_count": count})
                self.record_busy("dialogue", started)
            except Exception as exc:
                self.fail("dialogue", item, exc)
            finally:
                self.dialogue_queue.task_done()

    def audio_worker(self) -> None:
        while True:
            wait = time.monotonic()
            item = self.audio_queue.get()
            self.record_wait("audio", wait)
            try:
                if item is STOP:
                    self.qc_queue.put(STOP)
                    return
                started = time.monotonic()
                n = item["clip"]
                p = clip_paths(n)
                cmd = self.moss_python.split() + ["pipeline/tts_moss.py",
                       "--text", p["dialogue"].read_text(encoding="utf-8"),
                       "--output", str(p["wav"]), "--receipt", str(p["tts_receipt"]),
                       "--voice", os.environ.get("MOSS_TTS_VOICE", "Junhao"),
                       "--model-dir", "models"]
                run(cmd)
                receipt = json.loads(p["tts_receipt"].read_text())
                if receipt.get("status") != "REAL_WAV_VERIFIED" or receipt.get("sample_rate_hz") != 48000 or receipt.get("channels") != 2:
                    raise RuntimeError("MOSS receipt did not verify real 48 kHz stereo WAV")
                run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", p["wav"],
                     "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000",
                     "-ar", "48000", "-ac", "2", p["mixed"]])
                self.qc_queue.put(item)
                self.record_busy("audio", started)
            except Exception as exc:
                self.fail("audio", item["clip"], exc)
            finally:
                self.audio_queue.task_done()

    def qc_worker(self) -> None:
        while True:
            wait = time.monotonic()
            item = self.qc_queue.get()
            self.record_wait("qc", wait)
            try:
                if item is STOP:
                    self.enhance_queue.put(STOP)
                    return
                started = time.monotonic()
                n = item["clip"]
                p = clip_paths(n)
                run(self.align_python.split() + ["pipeline/whisperx_forced_align.py",
                     "--audio", p["mixed"], "--script", p["alignment_source"],
                     "--output", p["srt"], "--receipt", p["alignment_receipt"]])
                receipt = json.loads(p["alignment_receipt"].read_text())
                if receipt.get("status") != "FORCED_ALIGNMENT_PASS":
                    raise RuntimeError("WhisperX forced alignment did not PASS")
                self.enhance_queue.put(item)
                self.record_busy("qc", started)
            except Exception as exc:
                self.fail("qc", item["clip"], exc)
            finally:
                self.qc_queue.task_done()

    def enhance_worker(self) -> None:
        while True:
            wait = time.monotonic()
            item = self.enhance_queue.get()
            self.record_wait("enhance", wait)
            try:
                if item is STOP:
                    self.assembly_queue.put(STOP)
                    return
                started = time.monotonic()
                n = item["clip"]
                p = clip_paths(n)
                stills = p["root"] / "stills"
                make_stills(stills)
                # The current visual source is illustrative stills, not AI motion.
                meta = render(stills, p["mixed"], p["srt"], p["mp4"], 1280, 720, True)
                technical = validate_video(p["mp4"], p["mixed"], p["srt"], (1280, 720))
                clip_receipt = {
                    "episode_id": EPISODE_ID, "clip_id": f"{EPISODE_ID}-Clip-{n:02d}",
                    "clip_order": n, "video_type": "ILLUSTRATIVE_STILLS_NOT_AI_MOTION",
                    "resolution": "1280x720", "enhanced": True,
                    "duration_seconds": technical["duration_seconds"],
                    "sha256": technical["sha256"], "technical_checks": technical["checks"],
                    "watermark_scan": "NOT_VERIFIED",
                }
                p["clip_receipt"].write_text(json.dumps(clip_receipt, indent=2) + "\n", encoding="utf-8")
                write_metadata(n, qc_status="PASS", duration=technical["duration_seconds"],
                               file_sha=technical["sha256"])
                self.assembly_queue.put({"clip": n, "receipt": clip_receipt})
                self.record_busy("enhance", started)
            except Exception as exc:
                self.fail("enhance", item["clip"], exc)
            finally:
                self.enhance_queue.task_done()

    def validate_assembly_metadata(self) -> list[dict[str, Any]]:
        records = []
        for n in range(1, 10):
            path = clip_paths(n)["metadata"]
            if not path.is_file():
                raise RuntimeError(f"ASSEMBLY_METADATA_MISSING:{EPISODE_ID}-Clip-{n:02d}")
            meta = json.loads(path.read_text(encoding="utf-8"))
            if meta.get("episode_id") != EPISODE_ID:
                raise RuntimeError("Wrong episode clip")
            if meta.get("clip_id") != f"{EPISODE_ID}-Clip-{n:02d}":
                raise RuntimeError(f"ASSEMBLY_CLIP_ID_MISMATCH:{n}")
            if meta.get("story_arc") != STORY_ARC:
                raise RuntimeError(f"ASSEMBLY_STORY_ARC_MISMATCH:{n}")
            if not set(LOCKED).issubset(set(meta.get("continuity_keys", []))):
                raise RuntimeError(f"ASSEMBLY_CONTINUITY_KEYS_MISSING:{n}")
            records.append(meta)
        # Clip identity is authoritative. Correct a bad order label from the clip ID,
        # persist the correction, and assemble by the corrected order.
        records.sort(key=lambda m: int(m["clip_id"].rsplit("-", 1)[1]))
        corrected = []
        for expected_order, meta in enumerate(records, 1):
            if meta.get("clip_order") != expected_order:
                meta["clip_order"] = expected_order
                corrected.append(meta["clip_id"])
                clip_number = expected_order
                clip_paths(clip_number)["metadata"].write_text(
                    json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        if [m.get("clip_order") for m in records] != list(range(1, 10)):
            raise RuntimeError("ASSEMBLY_CLIP_ORDER_INVALID")
        for meta in records:
            if meta.get("qc_status") != "PASS":
                raise RuntimeError(f"ASSEMBLY_CLIP_NOT_QC_PASS:{meta.get('clip_id')}")
            n = int(meta["clip_order"])
            p = clip_paths(n)
            if not p["mp4"].is_file() or not meta.get("sha256") or digest(p["mp4"]) != meta["sha256"]:
                raise RuntimeError(f"ASSEMBLY_ARTIFACT_OR_SHA_MISMATCH:{meta.get('clip_id')}")
            if not meta.get("duration_seconds"):
                raise RuntimeError(f"ASSEMBLY_DURATION_MISSING:{meta.get('clip_id')}")
        self.order_corrections = corrected
        return records

    def assembly_worker(self) -> None:
        completed = []
        while True:
            wait = time.monotonic()
            item = self.assembly_queue.get()
            self.record_wait("assembly", wait)
            try:
                if item is STOP:
                    self.fix_done.wait()
                    started = time.monotonic()
                    log = {"episode_id": EPISODE_ID, "expected_clips": 9,
                           "received_clips": sorted(x["clip"] for x in completed),
                           "validation": "HOLD", "checks": [], "order_corrections": []}
                    try:
                        records = self.validate_assembly_metadata()
                        log["checks"].append("episode_id/story_arc/continuity/order/qc_status/SHA/duration: PASS")
                        log["order_corrections"] = getattr(self, "order_corrections", [])
                        files = [str(clip_paths(int(m["clip_order"]))["mp4"].resolve()) for m in records]
                        episode_root = Path("output") / EPISODE_ID.lower()
                        episode_root.mkdir(parents=True, exist_ok=True)
                        episode = episode_root / "episode.mp4"
                        listing = episode_root / "assembly-concat.txt"
                        listing.write_text("".join(f"file '{f}'\n" for f in files), encoding="utf-8")
                        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                             "-f", "concat", "-safe", "0", "-i", listing,
                             "-c", "copy", "-movflags", "+faststart", episode])
                        info = probe(episode)
                        streams = info.get("streams", [])
                        video = next((s for s in streams if s.get("codec_type") == "video"), {})
                        audio = next((s for s in streams if s.get("codec_type") == "audio"), {})
                        technical = (episode.is_file() and video.get("width") == 1280
                                     and video.get("height") == 720
                                     and video.get("avg_frame_rate") == "30/1"
                                     and audio.get("sample_rate") == "48000")
                        result = {
                            "episode_id": EPISODE_ID, "episode_mp4": str(episode),
                            "sha256": digest(episode), "duration_seconds": float(info["format"]["duration"]),
                            "resolution": "1280x720", "technical_checks_pass": technical,
                            "final_qc": "HOLD",
                            "hold_reasons": ["watermark scan not verified",
                                             "visuals are illustrative stills, not genuine AI motion footage"],
                        }
                        (episode_root / "final-qc.json").write_text(json.dumps(result, indent=2) + "\n")
                        log["episode_result"] = result
                        log["validation"] = "PASS_METADATA; FINAL_QC_HOLD"
                    except Exception as exc:
                        log["error"] = f"{type(exc).__name__}: {exc}"
                    Path("docs/assembly-validation.json").parent.mkdir(parents=True, exist_ok=True)
                    Path("docs/assembly-validation.json").write_text(json.dumps(log, indent=2) + "\n")
                    self.assembled.append(log)
                    self.record_busy("assembly", started)
                    return
                completed.append(item)
            finally:
                self.assembly_queue.task_done()


    def repair_clip(self, number: int) -> dict[str, Any]:
        """Rebuild one failed clip end-to-end; raise on any failed verification."""
        p = clip_paths(number)
        if not p["source"].is_file():
            raise FileNotFoundError(f"Missing dialogue: {p['source']}")
        turns = spoken_turns(p["source"])
        count = word_count(turns)
        if not 250 <= count <= 300:
            raise ValueError(f"spoken word count {count}; required 250-300")
        p["root"].mkdir(parents=True, exist_ok=True)
        p["dialogue"].write_text("\n".join(text for _, text in turns) + "\n", encoding="utf-8")
        write_alignment_source(turns, p["alignment_source"])

        run(self.moss_python.split() + ["pipeline/tts_moss.py",
            "--text", p["dialogue"].read_text(encoding="utf-8"),
            "--output", str(p["wav"]), "--receipt", str(p["tts_receipt"]),
            "--voice", os.environ.get("MOSS_TTS_VOICE", "Junhao"),
            "--model-dir", "models"])
        tts_receipt = json.loads(p["tts_receipt"].read_text(encoding="utf-8"))
        if (tts_receipt.get("status") != "REAL_WAV_VERIFIED"
                or tts_receipt.get("sample_rate_hz") != 48000
                or tts_receipt.get("channels") != 2):
            raise RuntimeError("MOSS receipt did not verify real 48 kHz stereo WAV")

        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", p["wav"],
             "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000",
             "-ar", "48000", "-ac", "2", p["mixed"]])
        run(self.align_python.split() + ["pipeline/whisperx_forced_align.py",
             "--audio", p["mixed"], "--script", p["alignment_source"],
             "--output", p["srt"], "--receipt", p["alignment_receipt"]])
        alignment = json.loads(p["alignment_receipt"].read_text(encoding="utf-8"))
        if alignment.get("status") != "FORCED_ALIGNMENT_PASS":
            raise RuntimeError("WhisperX forced alignment did not PASS")

        stills = p["root"] / "stills"
        make_stills(stills)
        render(stills, p["mixed"], p["srt"], p["mp4"], 1280, 720, True)
        technical = validate_video(p["mp4"], p["mixed"], p["srt"], (1280, 720))
        receipt = {
            "episode_id": EPISODE_ID, "clip_id": f"{EPISODE_ID}-Clip-{number:02d}",
            "clip_order": number, "video_type": "ILLUSTRATIVE_STILLS_NOT_AI_MOTION",
            "resolution": "1280x720", "enhanced": True,
            "duration_seconds": technical["duration_seconds"],
            "sha256": technical["sha256"], "technical_checks": technical["checks"],
            "watermark_scan": "NOT_VERIFIED", "repaired_by_fix_worker": True,
        }
        p["clip_receipt"].write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        write_metadata(number, qc_status="PASS", duration=technical["duration_seconds"],
                       file_sha=technical["sha256"])
        return receipt

    def fix_worker(self) -> None:
        while True:
            wait = time.monotonic()
            item = self.fix_queue.get()
            self.record_wait("fix", wait)
            try:
                if item is STOP:
                    (Path("output") / EPISODE_ID.lower() / "fix-queue.json").write_text(
                        json.dumps({"failed_items": self.errors, "repair_results": self.fix_log},
                                   indent=2) + "\n", encoding="utf-8")
                    self.fix_done.set()
                    return

                number = int(item["clip_order"])
                record: dict[str, Any] = {
                    "episode_id": item.get("episode_id"),
                    "clip_id": item.get("clip_id"),
                    "failed_stage": item.get("failed_stage"),
                    "initial_error": item.get("error"),
                    "initial_error_type": str(item.get("error", "UnknownError")).split(":", 1)[0],
                    "retry_count": 0,
                    "attempts": [],
                    "status": "RETRYING",
                }
                for attempt in range(1, 4):
                    record["retry_count"] = attempt
                    try:
                        receipt = self.repair_clip(number)
                        record["attempts"].append({"retry": attempt, "status": "PASS"})
                        record["status"] = "PASS"
                        record["repaired_sha256"] = receipt["sha256"]
                        record["duration_seconds"] = receipt["duration_seconds"]
                        self.assembly_queue.put({"clip": number, "receipt": receipt,
                                                 "repaired": True})
                        break
                    except Exception as repair_exc:
                        error = f"{type(repair_exc).__name__}: {repair_exc}"
                        record["attempts"].append({
                            "retry": attempt, "status": "FAIL",
                            "error_type": type(repair_exc).__name__, "error": str(repair_exc),
                        })
                if record["status"] != "PASS":
                    hold_error = "FIX_RETRIES_EXHAUSTED: " + json.dumps(record["attempts"])
                    metadata = write_metadata(number, qc_status="NEEDS_FIX", error=hold_error)
                    metadata["fix_status"] = "HOLD"
                    metadata["retry_count"] = 3
                    clip_paths(number)["metadata"].write_text(
                        json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
                    record["status"] = "HOLD"
                self.fix_log.append(record)
            except Exception as worker_exc:
                # A malformed queue item is logged without terminating the worker.
                self.fix_log.append({
                    "clip_id": item.get("clip_id") if isinstance(item, dict) else None,
                    "status": "HOLD", "worker_error": f"{type(worker_exc).__name__}: {worker_exc}",
                })
            finally:
                self.fix_queue.task_done()

    def run(self) -> dict[str, Any]:
        for n in range(1, 10):
            write_metadata(n, qc_status="NEEDS_FIX", error="NOT_PROCESSED_YET")
            self.dialogue_queue.put(n)

        workers = [
            threading.Thread(target=self.dialogue_worker, name="DialogueWorker"),
            threading.Thread(target=self.audio_worker, name="AudioWorker"),
            threading.Thread(target=self.qc_worker, name="QCWorker"),
            threading.Thread(target=self.enhance_worker, name="EnhanceWorker"),
            threading.Thread(target=self.assembly_worker, name="AssemblyWorker"),
            threading.Thread(target=self.fix_worker, name="FixQueueWorker"),
        ]
        for worker in workers:
            worker.start()
        self.dialogue_queue.put(STOP)
        self.dialogue_queue.join()
        self.audio_queue.join()
        self.qc_queue.join()
        self.enhance_queue.join()
        # Drain and finish all three repair attempts before assembly validates clips.
        self.fix_queue.put(STOP)
        self.fix_queue.join()
        self.assembly_queue.join()
        for worker in workers:
            worker.join()

        assembled_ok = assembly_is_valid(self.assembled)
        report = {
            "episode_id": EPISODE_ID,
            "pipeline": "threaded Queue-based staged factory",
            "queues": ["dialogue_queue", "audio_queue", "qc_queue",
                       "enhance_queue", "assembly_queue", "fix_queue"],
            "workers": ["DialogueWorker", "AudioWorker", "QCWorker",
                        "EnhanceWorker", "AssemblyWorker", "FixQueueWorker"],
            "clips_submitted": 9,
            "clips_needs_fix": sum(1 for x in self.fix_log if x.get("status") == "HOLD"),
            "clips_repaired": sum(1 for x in self.fix_log if x.get("status") == "PASS"),
            "fix_log": self.fix_log,
            "clips_assembled_candidates": len(self.assembled[0].get("received_clips", [])) if self.assembled else 0,
            "errors": self.errors,
            "stage_metrics": self.metrics,
            "assembled": assembled_ok,
            "assembly": self.assembled,
            "no_idle_claim": "Not asserted; per-stage queue wait and busy time are measured.",
        }
        (Path("output") / EPISODE_ID.lower() / "factory-line-run.json").write_text(json.dumps(report, indent=2) + "\n")
        return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episode", default="S1E01", choices=[f"S1E{n:02d}" for n in range(1, 9)])
    parser.add_argument("--align-python", default="conda run -n align python")
    parser.add_argument("--moss-python", default="conda run -n moss python")
    parser.add_argument("--resolution", default="720p", choices=["720p"])
    args = parser.parse_args()
    global EPISODE_ID
    EPISODE_ID = args.episode
    align_cmd = args.align_python.split()
    moss_cmd = args.moss_python.split()
    # subprocess helper accepts argv arrays; wrappers are expanded into executable argv.
    line = FactoryLine(" ".join(align_cmd), " ".join(moss_cmd), args.resolution)
    result = line.run()
    print(json.dumps(result, indent=2))
    unrepaired = any(item.get("status") == "HOLD" for item in result.get("fix_log", []))
    return 0 if result["assembled"] and not unrepaired else 1


if __name__ == "__main__":
    raise SystemExit(main())
