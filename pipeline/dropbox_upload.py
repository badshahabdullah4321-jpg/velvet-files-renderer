#!/usr/bin/env python3
"""Upload output/ recursively to Dropbox using DROPBOX_ACCESS_TOKEN.

Uses Dropbox upload sessions so large video files are not limited to the
single-request upload size. Secrets are never printed or written to disk.
"""
from __future__ import annotations
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.dropboxapi.com/2"
CONTENT = "https://content.dropboxapi.com/2"
CHUNK = 8 * 1024 * 1024

class DropboxError(RuntimeError):
    pass

def request(url: str, token: str, body: bytes, api_arg: dict | None = None,
            content_type: str = "application/octet-stream") -> bytes:
    headers = {"Authorization": f"Bearer {token}", "Content-Type": content_type}
    if api_arg is not None:
        headers["Dropbox-API-Arg"] = json.dumps(api_arg, separators=(",", ":"))
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        # Do not echo provider response bodies; they can contain sensitive data.
        raise DropboxError(f"Dropbox API returned HTTP {exc.code}") from None
    except Exception as exc:
        raise DropboxError(f"Dropbox request failed: {type(exc).__name__}") from None

def upload_file(path: Path, root: Path, token: str, remote_root: str) -> dict:
    relative = path.relative_to(root).as_posix()
    remote = remote_root.rstrip("/") + "/" + relative
    size = path.stat().st_size
    with path.open("rb") as handle:
        first = handle.read(CHUNK)
        if size <= CHUNK:
            raw = request(CONTENT + "/files/upload", token, first, {
                "path": remote, "mode": "overwrite", "autorename": False,
                "mute": True, "strict_conflict": False
            })
        else:
            started = json.loads(request(CONTENT + "/files/upload_session/start",
                                         token, first, {"close": False}))
            session = started["session_id"]
            offset = len(first)
            while offset + CHUNK < size:
                chunk = handle.read(CHUNK)
                request(CONTENT + "/files/upload_session/append_v2", token, chunk, {
                    "cursor": {"session_id": session, "offset": offset},
                    "close": False
                })
                offset += len(chunk)
            final_chunk = handle.read()
            raw = request(CONTENT + "/files/upload_session/finish", token, final_chunk, {
                "cursor": {"session_id": session, "offset": offset},
                "commit": {"path": remote, "mode": "overwrite", "autorename": False,
                           "mute": True, "strict_conflict": False}
            })
    result = json.loads(raw.decode("utf-8"))
    return {"local": relative, "dropbox_path": result.get("path_display", remote),
            "bytes": size, "status": "UPLOADED"}

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="output")
    parser.add_argument("--remote-root", default="/AI Series Studio/Review Drafts")
    args = parser.parse_args()
    token = os.environ.get("DROPBOX_ACCESS_TOKEN")
    if not token:
        print("BLOCKED: missing DROPBOX_ACCESS_TOKEN; no upload attempted.", file=sys.stderr)
        return 2
    root = Path(args.source).resolve()
    if not root.is_dir():
        print(f"BLOCKED: source directory does not exist: {root}", file=sys.stderr)
        return 2
    files = sorted(p for p in root.rglob("*") if p.is_file() and not p.is_symlink())
    if not files:
        print("No files found; nothing uploaded.")
        return 0
    try:
        results = [upload_file(p, root, token, args.remote_root) for p in files]
    except DropboxError as exc:
        print(f"UPLOAD_FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"uploaded_count": len(results), "files": results}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
