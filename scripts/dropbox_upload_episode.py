#!/usr/bin/env python3
"""Upload the verified final episode MP4 from Kaggle output to Dropbox.

Required environment:
  DROPBOX_APP_KEY, DROPBOX_APP_SECRET, DROPBOX_REFRESH_TOKEN
  DROPBOX_DESTINATION_FOLDER (defaults to the Season 1 S1E01 folder)
Only files named S1E01_FINAL.mp4 are accepted; POC clips/drafts are never uploaded.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CHUNK = 8 * 1024 * 1024
API = "https://api.dropboxapi.com/2"
CONTENT = "https://content.dropboxapi.com/2"


def request_json(url: str, payload: dict, token: str | None = None) -> dict:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=90) as response:
        raw = response.read()
    return json.loads(raw) if raw else {}


def get_access_token() -> str:
    values = ("DROPBOX_APP_KEY", "DROPBOX_APP_SECRET", "DROPBOX_REFRESH_TOKEN")
    missing = [key for key in values if not os.environ.get(key)]
    if missing:
        raise RuntimeError("Missing GitHub Actions secrets: " + ", ".join(missing))
    body = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "refresh_token": os.environ["DROPBOX_REFRESH_TOKEN"],
        "client_id": os.environ["DROPBOX_APP_KEY"],
        "client_secret": os.environ["DROPBOX_APP_SECRET"],
    }).encode()
    req = urllib.request.Request(
        "https://api.dropbox.com/oauth2/token",
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read())["access_token"]


def api_upload(token: str, file_path: Path, dropbox_path: str) -> dict:
    size = file_path.stat().st_size
    with file_path.open("rb") as source:
        first = source.read(CHUNK)
        start_req = urllib.request.Request(
            CONTENT + "/files/upload_session/start",
            data=first,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/octet-stream",
                "Dropbox-API-Arg": json.dumps({"close": False}),
            },
        )
        with urllib.request.urlopen(start_req, timeout=180) as response:
            session_id = json.loads(response.read())["session_id"]

        offset = len(first)
        while offset < size:
            block = source.read(CHUNK)
            is_last = offset + len(block) == size
            if is_last:
                arg = {"cursor": {"session_id": session_id, "offset": offset},
                       "commit": {"path": dropbox_path, "mode": "overwrite",
                                  "autorename": False, "mute": True}}
                endpoint = CONTENT + "/files/upload_session/finish"
            else:
                arg = {"cursor": {"session_id": session_id, "offset": offset},
                       "close": False}
                endpoint = CONTENT + "/files/upload_session/append_v2"
            req = urllib.request.Request(
                endpoint, data=block,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/octet-stream",
                    "Dropbox-API-Arg": json.dumps(arg),
                },
            )
            with urllib.request.urlopen(req, timeout=240) as response:
                result = response.read()
            offset += len(block)
        if size <= CHUNK:
            # Small files still need a finish call with the first chunk.
            finish = {"cursor": {"session_id": session_id, "offset": offset},
                      "commit": {"path": dropbox_path, "mode": "overwrite",
                                 "autorename": False, "mute": True}}
            req = urllib.request.Request(
                CONTENT + "/files/upload_session/finish", data=b"",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/octet-stream",
                    "Dropbox-API-Arg": json.dumps(finish),
                },
            )
            with urllib.request.urlopen(req, timeout=180) as response:
                result = response.read()
    return json.loads(result) if result else {}


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "kaggle-output")
    matches = list(root.rglob("S1E01_FINAL.mp4")) if root.exists() else []
    if len(matches) == 0:
        print("SKIPPED: no S1E01_FINAL.mp4 found. POC clips and temporary drafts are deliberately excluded.")
        return 0
    if len(matches) > 1:
        raise RuntimeError(
            f"Expected exactly one S1E01_FINAL.mp4 in {root}; found {len(matches)}. "
            "Refusing ambiguous delivery."
        )
    source = matches[0]
    if source.stat().st_size < 1_000_000:
        raise RuntimeError("Final MP4 is unexpectedly small; refusing Dropbox delivery.")
    folder = os.environ.get(
        "DROPBOX_DESTINATION_FOLDER",
        "/AI Series Studio/04_Episodes/Season 1/S1E01",
    ).rstrip("/")
    token = get_access_token()
    # Create the episode folder; an existing-folder conflict is expected and safe.
    try:
        request_json(API + "/files/create_folder_v2", {"path": folder, "autorename": False}, token)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        if "path/conflict/folder" not in body and "folder" not in body.lower():
            raise
    result = api_upload(token, source, folder + "/S1E01_FINAL.mp4")
    print(json.dumps({
        "status": "uploaded",
        "dropbox_path": result.get("path_display") or result.get("path_lower"),
        "size": result.get("size"),
        "source": source.name,
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Dropbox delivery failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
