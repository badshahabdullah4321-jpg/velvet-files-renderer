# Dropbox auto-upload setup

The upload script is `pipeline/dropbox_upload.py`. It reads `DROPBOX_ACCESS_TOKEN` from the process environment and uploads files recursively from `output/` to `/AI Series Studio/Review Drafts`. It does not print or persist the token.

**One-line setup (GitHub):** Open the repository → **Settings → Secrets and variables → Actions → New repository secret**; set the name to `DROPBOX_ACCESS_TOKEN` and paste the Dropbox access token as its value.

**Current status:** NOT CONNECTED / NOT UPLOADED. No token has been supplied as a repository secret, and no Dropbox upload has been attempted. Do not paste the token into chat or commit it to the repository.

Note: the canonical production repository is the private GitLab project `the-dominion/velvet-files-renderer`; GitLab CI would require a masked CI/CD variable with the same name. The GitHub-secret instruction applies only if the workflow is run from the GitHub mirror.
