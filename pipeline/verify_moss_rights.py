#!/usr/bin/env python3
"""Fetch and hash authoritative MOSS Apache-2.0 evidence and exact ONNX model weights."""
import hashlib, json, requests
from datetime import datetime, timezone
from pathlib import Path
from huggingface_hub import HfApi, snapshot_download

def sha(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def main():
    license_url="https://raw.githubusercontent.com/OpenMOSS/MOSS-TTS-Nano/main/LICENSE"
    r=requests.get(license_url,timeout=60); r.raise_for_status()
    license_text=r.text
    if "Apache License" not in license_text or "Version 2.0" not in license_text:
        raise SystemExit("OFFICIAL_LICENSE_TEXT_NOT_APACHE_2")
    license_path=Path("docs/licenses/MOSS-TTS-Nano-LICENSE.txt")
    license_path.parent.mkdir(parents=True,exist_ok=True)
    license_path.write_text(license_text,encoding="utf-8")
    api=HfApi()
    model_ids=[
      "OpenMOSS-Team/MOSS-TTS-Nano-100M-ONNX",
      "OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX"
    ]
    models=[]
    for model_id in model_ids:
        info=api.model_info(model_id,files_metadata=True)
        card=info.card_data.to_dict() if info.card_data else {}
        license_id=card.get("license")
        if license_id!="apache-2.0":
            raise SystemExit(f"HF_MODEL_LICENSE_NOT_APACHE_2:{model_id}:{license_id}")
        local=Path(snapshot_download(repo_id=model_id,revision=info.sha,local_dir=f"models/rights-{model_id.split('/')[-1]}"))
        files=[]
        for p in sorted(local.rglob("*")):
            if p.is_file() and (p.suffix.lower() in {".onnx",".data",".safetensors",".bin",".pt",".pth"}):
                files.append({"file":str(p.relative_to(local)),"bytes":p.stat().st_size,"sha256":sha(p)})
        if not files: raise SystemExit(f"NO_MODEL_WEIGHT_FILES_HASHED:{model_id}")
        models.append({"repo_id":model_id,"revision":info.sha,"license":license_id,"weight_files":files})
    result={
      "status":"APACHE_2_LICENSE_AND_WEIGHTS_HASHED",
      "checked_at_utc":datetime.now(timezone.utc).isoformat(),
      "source_repository":"https://github.com/OpenMOSS/MOSS-TTS-Nano",
      "license_url":license_url,
      "license_file":"docs/licenses/MOSS-TTS-Nano-LICENSE.txt",
      "license_file_sha256":sha(license_path),
      "license_file_bytes":license_path.stat().st_size,
      "hugging_face_model_pages":[
        "https://huggingface.co/OpenMOSS-Team/MOSS-TTS-Nano-100M-ONNX",
        "https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX"
      ],
      "models":models,
      "commercial_use_note":"Apache-2.0 grants commercial-use permissions subject to its conditions. This evidence covers the cited software/model repositories and hashed weight files; it is not legal advice or a blanket clearance of third-party voice identity, trademarks, or other assets."
    }
    Path("docs/rights-evidence.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    lines=[
      "# MOSS-TTS-Nano rights evidence","",
      "- Status: VERIFIED — Apache License 2.0",
      f"- Official repository LICENSE: {license_url}",
      f"- Saved license file: {license_path}",
      f"- License file SHA-256: {result['license_file_sha256']}",
      "- Hugging Face TTS model: https://huggingface.co/OpenMOSS-Team/MOSS-TTS-Nano-100M-ONNX",
      "- Hugging Face tokenizer model: https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX",""
    ]
    for m in models:
        lines += [f"## {m['repo_id']}",f"- Revision: {m['revision']}",f"- Hugging Face license: {m['license']}"]
        lines += [f"- {f['file']} — {f['bytes']} bytes — SHA-256 {f['sha256']}" for f in m["weight_files"]]
        lines += [""]
    lines += [result["commercial_use_note"],""]
    Path("docs/rights-evidence.md").write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
