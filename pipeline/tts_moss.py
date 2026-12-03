#!/usr/bin/env python3
"""MOSS-TTS-Nano ONNX CPU adapter for The Velvet Files.

Calls the official OpenMOSS CLI and verifies native 48 kHz stereo WAV output.
The built-in voice preset avoids inventing or requiring a reference recording.
"""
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
    parser.add_argument("--receipt", help="Optional path for the verified WAV receipt JSON.")
    parser.add_argument("--voice", default=os.environ.get("MOSS_TTS_VOICE", "Junhao"))
    parser.add_argument("--model-dir", default=os.environ.get("MOSS_TTS_ONNX_MODEL_DIR", "models"))
    args = parser.parse_args()

    output = Path(args.output).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    model_dir = Path(args.model_dir).expanduser()

    try:
        from moss_tts_nano.cli import main as official_cli_main

        # Official ONNX backend supports built-in voices and CPU inference.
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

        digest = hashlib.sha256(output.read_bytes()).hexdigest()
        receipt = {
            "status": "PASS",
            "engine": "MOSS-TTS-Nano",
            "output": str(output),
            "format": info.format,
            "sample_rate": info.samplerate,
            "channels": info.channels,
            "frames": info.frames,
            "duration_seconds": info.duration,
            "sha256": digest,
            "voice": args.voice,
            "model_dir": str(model_dir),
        }
        if args.receipt:
            receipt_path = Path(args.receipt).expanduser()
            receipt_path.parent.mkdir(parents=True, exist_ok=True)
            receipt_path.write_text(json.dumps(receipt, indent=2) + "\\n", encoding="utf-8")
            print(f"MOSS_TTS_RECEIPT={receipt_path}")
        print(f"MOSS_TTS_OUTPUT={output}")
        print(f"MOSS_TTS_SAMPLE_RATE={info.samplerate}")
        print(f"MOSS_TTS_CHANNELS={info.channels}")
        print(f"MOSS_TTS_FRAMES={info.frames}")
        print(f"MOSS_TTS_SHA256={digest}")
        return 0
    except Exception as exc:
        print(f"MOSS_TTS_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
