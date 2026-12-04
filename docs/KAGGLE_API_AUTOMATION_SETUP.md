# Kaggle API automation — S1E01 GPU POC

This workflow submits the repository notebook to Kaggle through the official Kaggle CLI.

## Safety defaults
- The workflow is manual only.
- `run_gpu` defaults to `false`; this only uploads/saves a Kaggle kernel version with `--no-run`.
- GPU execution happens only when the workflow is deliberately dispatched with `run_gpu=true`.
- GPU execution consumes the user's Kaggle accelerator quota and is not automatic.
- This workflow does not attach to or control an already-open interactive Kaggle session.
- It does not publish to YouTube.

## One-time account setup
1. In Kaggle, create an API access token using Kaggle's account settings.
2. In this GitHub repository, open Settings → Secrets and variables → Actions → New repository secret.
3. Name the secret `KAGGLE_API_TOKEN` and paste the token directly into GitHub. Never paste it into ChatGPT, notebook cells, or repository files.
4. The workflow dispatch form asks for the Kaggle username (not email).

## Run
After this workflow is available on the repository's default branch:
1. Open Actions → Kaggle GPU POC.
2. Select Run workflow and choose branch `production/s1e01-draft-clips`.
3. Enter the Kaggle username.
4. Leave `run_gpu=false` for the first safe upload-only check.
5. Do not select `run_gpu=true` until the notebook/model code, model compatibility, and expected quota cost have been reviewed.

## Important current limitation
The current notebook is a planning/scaffold notebook and has not been runtime-validated. An upload-only test can confirm credentials and API submission, but it does not prove that the Wan model will load or generate a clip. Do not treat it as a completed motion POC.
