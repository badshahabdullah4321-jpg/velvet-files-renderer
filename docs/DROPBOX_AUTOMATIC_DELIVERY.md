# Dropbox automatic episode delivery

## What this wiring does
- The GPU-enabled Kaggle workflow waits for the notebook run to finish.
- It downloads Kaggle kernel outputs.
- It uploads only a file named exactly `S1E01_FINAL.mp4` to:
  `/AI Series Studio/04_Episodes/Season 1/S1E01/S1E01_FINAL.mp4`
- The uploader uses Dropbox OAuth refresh-token authentication and chunked upload sessions, so it is suitable for large episode files.
- Credentials are read only from GitHub Actions Secrets. They are never stored in the repository or printed in logs.
- The current 5-second POC output is deliberately excluded. The current notebook does not yet produce the final 15–20 minute episode file, so a POC run will log SKIPPED rather than mislabel a clip as a finished episode.

## One-time account setup still required
Create a Dropbox API app in the Dropbox App Console:
1. Choose **Scoped access** and **Full Dropbox** (or App folder only if the destination folder is moved inside that app's folder).
2. Enable the `files.content.write` scope.
3. Generate an OAuth refresh token for the app. Do not paste it into ChatGPT or commit it to GitHub.
4. In the GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret** and add:
   - `DROPBOX_APP_KEY`
   - `DROPBOX_APP_SECRET`
   - `DROPBOX_REFRESH_TOKEN`

The existing `KAGGLE_API_TOKEN` secret is also required for Kaggle status/output retrieval.

## Current limitations / acceptance criteria
- Dropbox folder `/AI Series Studio/04_Episodes/Season 1` was verified to exist and be empty at setup time. The uploader creates its `S1E01` child folder on first delivery.
- No final S1E01 MP4 currently exists in Kaggle output; only the 5-second POC pipeline is present. The upload step will safely skip until the episode assembler produces `S1E01_FINAL.mp4`.
- No Dropbox credentials were available to validate OAuth or a real file transfer.
- Therefore this is **integration code added, not an end-to-end delivery test**. Do not report Dropbox delivery as live until the secrets are configured and a final MP4 is observed in Dropbox.
