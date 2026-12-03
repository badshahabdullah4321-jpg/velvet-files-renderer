# S1E01 — 9-clip parallel prompt pack
**Show:** THE BLACK INDEX  
**Channel:** THE VELVET FILES  
**Format:** YouTube show  
**POC:** 1 clip × 5 seconds first; 9 clips × 5 seconds = 45 seconds total test reel.

## Production locks
- GPU method is the main method. Generate genuine motion at 720p where supported, then upscale with Real-ESRGAN to 1920×1080. Wan 2.1 T2V-1.3B fallback is 480p-class only; do not label it native 720p.
- Website method is a separate parallel backup: exactly one account per platform (Kling, Hailuo, Vidu, Luma). No multi-account limit evasion.
- No VRAM pooling. Each provider renders separate work on its own GPU.
- No live provider transfer. User manually carries checkpoint and files between provider sessions.
- No still-image/Ken-Burns output counts as genuine motion.
- No invented dialogue, character appearance, prop markings, canon, or story facts. Missing remains missing.
- All outputs remain POC/backup until watermark, commercial-use rights, visual quality and human review are cleared. YouTube publishing remains BLOCKED.

## Shared cinematic language
Use a restrained, photorealistic live-action thriller aesthetic: deliberate camera movement, physically coherent motion, natural lens behavior, realistic material response, motivated low-key practical lighting, controlled highlights, subtle film grain, consistent contrast and color response, clean motion cadence, believable depth and spatial continuity. Avoid the synthetic “AI video” look. Keep each clip visually simple enough to preserve continuity. No title cards or subtitles generated into the picture; add typography in post only after approval.

**Global negative prompt:** frozen still, slideshow, Ken Burns, no motion, jitter, flicker, frame warping, morphing geometry, inconsistent object identity, extra props, invented insignia, unreadable pseudo-text, visible watermark, logos, subtitles, cartoon, game-engine render, plastic skin, oversharpening, excessive bloom, artificial camera shake.

## Clip 01 — GPU POC (Kaggle first)
**Status:** NOT RUN until the notebook is actually launched and output is generated.  
**Canon source:** current S1E01 Clip 01 dialogue file establishes a sealed file, X-14, R-7, H-06 archive vault, gatekeeper role and the rule that the file stays closed. It does not establish exact prop design or character appearance.

**Prompt (approved-facts-only visual):**
A restrained live-action cinematic shot of a sealed file, kept closed, in a secure archive-vault setting. The camera makes a slow, physically coherent push-in toward the sealed file; subtle environmental motion only, natural lens depth, realistic material response, controlled practical low-key lighting, fine film texture, photorealistic live-action cinematography. No person or face is visible. The seal remains intact and the case never opens. No readable text, no invented labels, no logos, no extra props, no new story information.

**Negative:** use the global negative prompt.  
**GPU path:** LTX-Video 720p attempt → Wan 2.2 TI2V-5B 4-bit fallback → Wan 2.1 T2V-1.3B 480p fallback → Real-ESRGAN → 1080p MP4 + SHA-256.  
**Important:** T4 5-second completion is not guaranteed. Any failure must be logged, not hidden.

## Clips 02–06 — GPU method (future slots)
These are allocation slots only. Do not invent their scenes. Populate each prompt from the corresponding approved script/shot list before rendering.

| Clip | Provider allocation | Model route | Prompt status |
|---|---|---|---|
| 02 | Kaggle (same session if quota permits) | LTX → Wan 2.2 Q4 → Wan 1.3B 480p | MISSING — source shot not attached to this pack |
| 03 | Kaggle (same session if quota permits) | LTX → Wan 2.2 Q4 → Wan 1.3B 480p | MISSING — source shot not attached to this pack |
| 04 | Colab (manual launch) | LTX → Wan 2.2 Q4 → Wan 1.3B 480p | MISSING — source shot not attached to this pack |
| 05 | Colab (manual launch) | LTX → Wan 2.2 Q4 → Wan 1.3B 480p | MISSING — source shot not attached to this pack |
| 06 | Colab (manual launch) | LTX → Wan 2.2 Q4 → Wan 1.3B 480p | MISSING — source shot not attached to this pack |

For clips 04–06, Colab is a separate manually started runtime. It does not receive Kaggle's live process or GPU memory. Copy checkpoint/artifacts manually and resume at the next incomplete clip.

## Clips 07–09 — separate website platforms (parallel backup)
Each website receives one account only. Website outputs are not accepted as final YouTube masters until the actual export resolution, watermark status, terms and commercial-use rights are checked.

### Clip 07 — Kling (one account)
**Prompt:** Use the approved scene prompt for Clip 07 from the source shot list. Preserve the shared cinematic language above. Do not add any character, prop, location, dialogue or event not present in the approved source.  
**Negative:** global negative prompt.  
**Export check:** native resolution, watermark, duration, downloadability, rights, generation date and account credit cost.  
**Current prompt content:** MISSING — do not generate until approved source shot is supplied.

### Clip 08 — Hailuo (one account)
**Prompt:** Use the approved scene prompt for Clip 08 from the source shot list. Preserve the shared cinematic language above. Do not add any character, prop, location, dialogue or event not present in the approved source.  
**Negative:** global negative prompt.  
**Export check:** native resolution, watermark, duration, downloadability, rights, generation date and account credit cost.  
**Current prompt content:** MISSING — do not generate until approved source shot is supplied.

### Clip 09 — Vidu + Luma (one account on each platform; parallel candidates)
**Prompt:** Use the approved scene prompt for Clip 09 from the source shot list. Preserve the shared cinematic language above. Do not add any character, prop, location, dialogue or event not present in the approved source.  
**Negative:** global negative prompt.  
**Export check:** native resolution, watermark, duration, downloadability, rights, generation date and account credit cost. Run one independent candidate on Vidu and one on Luma, each using its own single account and its own platform-native credits. Compare both exports; select only after rights, watermark and quality checks. This is two platform candidates for the same Clip 09 slot, not a tenth clip.  
**Current prompt content:** MISSING — do not generate until approved source shot is supplied.

## Cross-platform consistency checklist
- Same approved scene meaning; no added story facts.
- Consistent color response, contrast, lens language and motion cadence.
- No character faces until approved character reference images exist.
- No visible text unless the source explicitly requires it and exact wording is provided.
- Compare motion continuity, anatomy/object integrity, flicker, temporal stability, detail retention and audio sync.
- Record actual model, provider/platform, date, duration, output dimensions, watermark result, rights result, SHA-256 and reviewer decision.

## Rights / release gate
No assumption that a free tier grants commercial rights. Verify each platform's current terms and plan-specific license before any monetized use. POC exports are not automatically cleared for final use. YouTube publishing stays BLOCKED pending explicit user approval.
