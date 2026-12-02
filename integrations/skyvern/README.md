# Skyvern browser automation integration

Status: repository scaffold only — Skyvern is NOT deployed or connected to a running browser server yet.

## Goal
Use Skyvern as the primary browser-automation engine for the Velvet Files workflow, subject to a free/no-card deployment and model path.

## Important architecture
- GitHub stores this integration's configuration and versioned setup notes.
- A persistent Skyvern server must run on a separate machine or hosting environment.
- GitHub Actions runners are not a persistent browser host; do not treat a successful CI job as a live Skyvern connection.
- Skyvern self-hosting supports Docker Compose and can be configured with a local model provider such as Ollama. Server, browser, storage and model resources are still required.

## Safety and cost rules
- Do not add API keys, passwords, cookies, browser profiles, or credential-vault exports to Git.
- Do not enable paid cloud services, paid model APIs, billing, or card verification.
- Prefer local/open-source model inference where a suitable runtime is available.
- Disable Skyvern telemetry unless explicitly approved: set `SKYVERN_TELEMETRY=false`.
- Do not expose the Skyvern API or UI publicly without authentication and TLS.
- Do not run production account actions until the user approves the target environment and a smoke test passes.

## Next deployment prerequisites
1. An always-on host with Docker Compose (or a compatible server runtime).
2. Enough RAM/CPU/storage for the Skyvern API, browser and database.
3. A reachable local-model endpoint, or an explicitly approved free model endpoint.
4. A private, authenticated network route from the automation client to Skyvern.
5. A successful health check and harmless browser smoke test.

## Current result
This file only records the intended integration. It does not install dependencies, provision hosting, start containers, connect a model, or prove that browser automation works.
