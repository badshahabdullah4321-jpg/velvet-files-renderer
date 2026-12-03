#!/usr/bin/env python3
"""Non-billing Wan2.1 1.3B split-method availability probe; never fabricates generation."""
import argparse,json,os,platform
from datetime import datetime,timezone
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument("--report",type=Path,required=True);a=p.parse_args()
 try:
  import torch
  cuda=torch.cuda.is_available()
  gpu=torch.cuda.get_device_name(0) if cuda else None
  vram=round(torch.cuda.get_device_properties(0).total_memory/1024**3,2) if cuda else None
 except Exception as e: cuda=False;gpu=None;vram=None;torch_error=f"{type(e).__name__}: {e}"
 endpoint=bool(os.getenv("WAN21_GPU_ENDPOINT"))
 result={"receipt_type":"VELVET_WAN21_13B_SPLIT_PROBE_V1","timestamp_utc":datetime.now(timezone.utc).isoformat(),
  "model_target":"Wan2.1 T2V 1.3B split/low-memory method","host":platform.platform(),
  "local_cuda_available":cuda,"gpu_name":gpu,"vram_gib":vram,"remote_gpu_endpoint_configured":endpoint,
  "status":"READY_TO_ATTEMPT" if cuda or endpoint else "HOLD_NO_GPU_WORKER_OR_ENDPOINT",
  "ai_video_generated":False,"reason":"This runner has no attached CUDA GPU and no configured no-cost remote GPU endpoint." if not cuda and not endpoint else "Availability detected; generation not run by this probe.",
  "billing_or_paid_provider_used":False}
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps(result,indent=2));return 0
if __name__=="__main__":raise SystemExit(main())
