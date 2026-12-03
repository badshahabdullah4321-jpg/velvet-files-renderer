"""Manifest and master-register loaders. Missing episodes fail closed."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
ROOT=Path(__file__).resolve().parents[1]
MASTER_PATH=ROOT/"canon/master-register.json"
MANIFEST_PATH=ROOT/"config/season1/episodes.json"
class ConfigurationError(RuntimeError): pass
def _load(path: Path, code: str) -> dict[str, Any]:
    if not path.is_file(): raise ConfigurationError(code)
    try: data=json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc: raise ConfigurationError(f"INVALID_JSON:{path}:{exc}") from exc
    if not isinstance(data,dict): raise ConfigurationError(f"INVALID_ROOT:{path}")
    return data
def load_master_register() -> dict[str, Any]:
    data=_load(MASTER_PATH,"MASTER_REGISTER_MISSING")
    if data.get("canon_policy",{}).get("invent") is not False:
        raise ConfigurationError("CANON_POLICY_MUST_FORBID_INVENTION")
    expected={
      "X-14":"central sealed case file, suppressed Velvet Files case",
      "R-7":"Rule 7 requiring two authorized signatures",
      "H-06":"Archive Room H-06 physical vault/hall",
      "Peter Hales":"Senior Archivist/gatekeeper controlling X-14 access and enforcing R-7, not opening files himself"
    }
    if data.get("locked_terms") != expected: raise ConfigurationError("CANON_LOCK_MISMATCH")
    return data
def load_episode(episode_id: str) -> dict[str, Any]:
    register=load_master_register()
    data=_load(MANIFEST_PATH,"EPISODE_MANIFEST_MISSING")
    episode=data.get("episodes",{}).get(episode_id)
    if episode is None or episode.get("status")=="MISSING":
        raise ConfigurationError(f"EPISODE_NOT_FOUND:{episode_id}")
    if episode_id=="S1E02":
        if episode.get("status")!="PROVISIONAL_NOT_CANON_LOCKED":
            raise ConfigurationError("CANON_LOCK_MISMATCH:S1E02_STATUS")
        if episode.get("title")!="The Empty Well" or episode.get("source_title")!="The Missing Index" or episode.get("title_status")!="PROVISIONAL_TITLE_CONFLICT":
            raise ConfigurationError("CANON_LOCK_MISMATCH:S1E02_TITLE")
        if episode.get("continuity_keys") != ["X-14","R-7","H-06","Peter Hales"]:
            raise ConfigurationError("CANON_LOCK_MISMATCH:S1E02_CONTINUITY")
    episode["_master_register"]=register
    return episode
