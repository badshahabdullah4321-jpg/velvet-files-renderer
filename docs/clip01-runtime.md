# Clip 01 production runtime

- \`pipeline/tts_moss.py\` invokes the official OpenMOSS ONNX CPU runtime from the pinned source commit and normalizes/validates PCM16 48 kHz stereo WAV.
- \`pipeline/video_gen.py\` is a temporary finishing path: Pillow creates eight illustrative stills, FFmpeg burns the subtitle and mixes the WAV. This is explicitly **not AI-generated video**.
- \`pipeline/clip01_runner.py\` measures actual end-to-end execution and updates \`docs/s1e01-time-log.md\`.
- \`pipeline/wan21_split_probe.py\` records whether this hosted runner has a CUDA GPU or configured remote GPU endpoint. It never claims generation when neither exists.
- GitHub Actions runs on pushes to \`production/s1e01-draft-clips\`, saves generated media/receipts back to that branch, and never writes to \`main\`.

The model runtime and model weights are fetched at workflow runtime from official OpenMOSS/Hugging Face public repositories. No paid endpoint, Kaggle or FLUX is used.
