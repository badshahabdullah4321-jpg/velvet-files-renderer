#!/usr/bin/env python3
"""MOSS-TTS-Nano ONNX CPU adapter for The Velvet Files."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate verified 48 kHz stereo speech with MOSS-TTS-Nano.")
    parser.add_argument("--text", required=True, help="Text to synthesize.")
    parser.add_argument("--output", required=True, help="Destination WAV path.")
    parser.add_argument("--receipt", required=True, help="JSON receipt destination.")
    parser.add_argument("--voice", default=os.environ.get("MOSS_TTS_VOICE", "Junhao"))
    parser.add_argument("--model-dir", default=os.environ.get("MOSS_TTS_ONNX_MODEL_DIR", "models"))
    args = parser.parse_args()

    output = Path(args.output).expanduser()
    receipt_path = Path(args.receipt).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    model_dir = Path(args.model_dir).expanduser()

    try:
        from moss_tts_nano.cli import main as official_cli_main

        result = official_cli_main([
            "generate",
            "--backend", "onnx",
            "--mode", "voice_clone",
            "--voice", args.voice,
            "--onnx-model-dir", str(model_dir),
            "--execution-provider", "cpu",
            "--text", args.text,
            "--output", str(output),
        ])
        if result not in (None, 0):
            raise RuntimeError(f"Official MOSS-TTS-Nano CLI returned {result!r}")
        if not output.is_file():
            raise FileNotFoundError(f"MOSS-TTS-Nano completed without creating WAV: {output}")

        import soundfile as sf
        info = sf.info(str(output))
        if info.format != "WAV":
            raise RuntimeError(f"Expected WAV output, received format={info.format!r}")
        if info.samplerate != 48000:
            raise RuntimeError(f"Expected 48000 Hz output, received {info.samplerate} Hz")
        if info.channels != 2:
            raise RuntimeError(f"Expected stereo (2 channels), received {info.channels} channel(s)")

        receipt = {
            "status": "REAL_WAV_VERIFIED",
            "generator": "MOSS-TTS-Nano ONNX CPU",
            "wav": str(output),
            "sample_rate_hz": info.samplerate,
            "channels": info.channels,
            "frames": info.frames,
            "duration_seconds": info.duration,
            "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            "voice": args.voice,
        }
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(receipt, indent=2))
        return 0
    except Exception as exc:
        print(f"MOSS_TTS_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
