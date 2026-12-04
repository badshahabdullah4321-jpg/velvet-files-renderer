# Kaggle API automation — S1E01 GPU POC

This workflow submits the repository notebook to Kaggle through the official Kaggle CLI.

## Safety defaults
- The workflow is manual only.
- `run_gpu` defaults to `false`; this only uploads/saves a Kaggle kernel version with `--no-run`.
- GPU execution happens only when deliberately dispatched with `run_gpu=true`.
- GPU execution consumes Kaggle accelerator quota and is not automatic.
- This workflow does not attach to or control an already-open interactive Kaggle session.
- It does not publish to YouTube.

## One-time account setup
1. In Kaggle, create an API access token using Kaggle account settings.
2. In this GitHub repository, open Settings → Secrets and variables → Actions → New repository secret.
3. Name the secret `KAGGLE_API_TOKEN` and paste the token directly into GitHub. Never paste it into ChatGPT, notebook cells, or repository files.
4. The workflow input accepts the exact Kaggle username/handle or the public profile URL (for example, `https://www.kaggle.com/<handle>`). Do not enter a display name with spaces.

## Run
1. Open Actions → Kaggle GPU POC.
2. Select Run workflow and choose branch `main`.
3. Enter the exact Kaggle handle or public profile URL.
4. Leave `run_gpu=false` for the safe upload-only check.
5. Do not select `run_gpu=true` until the notebook/model route is validated and the user explicitly approves GPU quota use.

## Current limitations
- The latest recorded upload-only run failed before a confirmed Kaggle submission because the input was a display name, not a handle.
- The notebook is a scaffold and has not been runtime-validated.
- The currently configured Wan 2.1 T2V-1.3B path is 480p. The notebook now fails closed until a verified 720p-native route is configured.
- An upload-only test confirms credentials and API submission only; it does not prove that the Wan model will load or generate a clip.
