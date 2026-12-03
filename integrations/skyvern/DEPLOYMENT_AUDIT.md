# Browser automation deployment audit — 2026-12-03

## Verified repository state
- Repository: `badshahabdullah4321-jpg/velvet-files-renderer`
- Default branch: `main`
- Skyvern scaffold commit: `303cd9b23790a53612138af8ef7f0dc354d8e1be`
- The scaffold is documentation only. It does not install or run Skyvern.
- No deployment configuration, Docker Compose stack, running endpoint, health-check receipt, or browser smoke-test receipt is present in the scaffold commit.

## Skyvern options

### Skyvern Cloud
- Official pricing page currently advertises a $0 Free tier with 5,000 credits and one concurrent run.
- The pricing page says the free tier has no credit-card requirement.
- Credits are finite; this is not an unlimited production option. Treat the advertised 5,000 credits as a trial/prototype allowance, not a sustainable unlimited pipeline.
- A Cloud account and API/MCP authorization would still need to be created and explicitly connected. No account connection is evidenced in this repository.

Source: https://www.skyvern.com/pricing/

### Self-hosted
- Official documentation supports a local server through `pip install "skyvern[server]"` or a full Docker Compose stack.
- Docker Compose starts PostgreSQL, the Skyvern API/browser service, and the web UI.
- The host must remain available; browser runs consume substantial memory.
- A model provider is required. Local Ollama is supported, but the host must also run the model and expose its endpoint.
- Self-hosting avoids Skyvern Cloud run credits, but does not make compute, storage, electricity, or model inference unlimited/free.
- GitHub Actions is not a persistent browser host and must not be treated as a live deployment.

Source: https://github.com/Skyvern-AI/skyvern/blob/main/docs/developers/self-hosted/overview.mdx

## LaVague assessment
- LaVague is an open-source developer framework, not a hosted browser service.
- Its documented quickstart defaults to an OpenAI API configuration/key.
- The docs allow alternative local/remote models, but warn that open-source multimodal model performance varies and may be inadequate.
- It requires a running Selenium/Playwright browser driver and an environment to host the agent. No ChatGPT-native LaVague connection is evidenced here.

Sources:
- https://docs.lavague.ai/en/latest/
- https://docs.lavague.ai/en/latest/docs/get-started/FAQs/

## Current integration decision
- Keep the already-connected TinyFish integration as the working ChatGPT browser path.
- Do not claim Skyvern or LaVague is connected.
- Do not deploy to a paid host, enable billing, or enter card details.
- Do not put credentials, cookies, API keys, or browser profiles in this repository.
- Skyvern Cloud Free may be considered only for a small proof-of-concept after the user explicitly connects the account; its 5,000 credits are not suitable as an unlimited production guarantee.
- Self-hosted Skyvern remains blocked until a suitable always-on host with Docker/Python, persistent storage, sufficient memory, and a free/local model endpoint is available.

## Acceptance checks before calling Skyvern operational
1. Deployment endpoint exists and is reachable.
2. Health endpoint returns success.
3. Authentication is enabled; no public unauthenticated API/UI.
4. Telemetry is disabled with `SKYVERN_TELEMETRY=false` unless separately approved.
5. A harmless browser smoke test completes and produces a run receipt.
6. No paid billing, card verification, or unapproved API spend is enabled.

**Status: NOT DEPLOYED — NOT CONNECTED — NOT PRODUCTION READY.**
