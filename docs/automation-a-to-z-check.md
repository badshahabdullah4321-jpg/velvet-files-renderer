# Automation A-to-Z Check — Fallback and Evidence Status

**Checked:** 2026-12-03  
**Branch:** production/s1e01-draft-clips  
**Main:** untouched; no merge performed.

## GitHub Actions / GitLab fallback
- Run 47107993926 shows the “Optional GitLab fallback dispatch” step as SKIPPED.
- The workflow's current conditional was `failure() || steps.production.outcome == 'failure'`.
- The production step uses `continue-on-error: true`; GitHub step outcome and job failure state can differ.
- The workflow condition has been changed to `if: always()` so the fallback step no longer skips solely because the preceding GitHub production step used `continue-on-error`.
- The workflow still requires `GITLAB_TRIGGER_TOKEN` and `GITLAB_PROJECT_ID` secrets. Their presence and a successful GitLab pipeline dispatch have not been verified.
- **Fallback live status: NOT VERIFIED.** The step will execute its credential check, but cannot dispatch without valid secrets.

## Hugging Face / Replit
**STATUS: NOT IMPLEMENTED — needs credentials/configuration.**
- Hugging Face fallback: no authenticated endpoint, token, repository/model destination, or executable dispatch path is established in the inspected repository/workflow.
- Replit fallback: no deployment endpoint, API credential, project identifier, or executable dispatch path is established in the inspected repository/workflow.
- No credentials were requested or fabricated. No fallback is claimed live.

## Rights evidence recovery
- Step 6 run 47105900813 uploaded artifact 15721047278 containing `docs/rights-evidence.md`, `docs/rights-evidence.json`, the MOSS licence file and clip outputs.
- Step 6's commit `5395c7d` was rejected as non-fast-forward.
- The rights evidence files are not visible at the inspected production branch head.
- The Step 6 logs exposed the license-file SHA-256 and 12 model-weight SHA-256 values. These have now been recorded in `docs/rights-evidence.md`.
- `docs/rights-evidence.md` was committed and fetched back from the target branch successfully.
- **Rights evidence branch visibility: YES.** This verifies repository visibility and recorded log evidence, not independent legal review.

## Release
- Run 47107993926: the release step failed while uploading `clip01.mp4` to the release assets endpoint (HTTP 404 from `uploads.github.com`).
- Run artifact 15718654082 uploaded successfully.
- The workflow was changed to create or update a metadata-only draft release and keep MP4 files in the Actions artifact, avoiding the failing direct asset-upload path.
- **Release fix is not yet verified by a successful rerun.**

## Production safeguards
- No merge.
- No publish approval.
- No paid service or TinyFish payment.
- No Google account selection.
- No new Google Flow test.
- Do not trigger another Season 1 run until the missing deliverables and evidence have been verified.
