# Architecture

## High-level flow

```mermaid
graph LR
    Engineer[Hardware Engineer] -->|POST /api/analyze| Router[FastAPI router]
    Router --> Validator[Pydantic validation]
    Validator --> Service[Claude service wrapper]
    Service -->|messages.create| Anthropic[(Claude API)]
    Anthropic -->|JSON text| Service
    Service --> Parser[JSON parser + error mapping]
    Parser --> Router
    Router -->|AnalysisResponse| Engineer

    Router -.->|counter+histogram| Metrics[/metrics endpoint/]
    Metrics -.-> Prom[(Prometheus scrape)]
```

## Module layout

```
backend/
├── main.py              # FastAPI factory; mounts routers and /metrics
├── config.py            # Settings dataclass loaded from env
├── metrics.py           # Prometheus Counter/Histogram + ASGI app
├── models/
│   └── analysis.py      # AnalysisRequest, AnalysisResponse
├── routers/
│   ├── health.py        # GET /health
│   └── analyze.py       # POST /api/analyze
└── services/
    └── claude_client.py # AsyncAnthropic wrapper + prompt builder
```

## Design choices

- **Async all the way.** FastAPI + `AsyncAnthropic` so request handlers do not block the event loop while waiting on the LLM.
- **Settings via env.** No hard-coded model name or temperature — swap models without a redeploy.
- **Observability first.** A `/metrics` endpoint is mounted from day one; latency and error rates are visible per route + status code.
- **Failure modes are explicit.** Bad JSON from the model → `502`. Anything else upstream → `500`. Pydantic enforces 422 on bad input.
- **Tests mock at the SDK boundary.** `backend.routers.analyze.anthropic_client.messages.create` is patched with `AsyncMock`, so no network calls happen in CI.

## What is NOT implemented (yet)

See the [Roadmap](../README.md#roadmap) — PDF ingestion, retrieval, multi-step agentic flows, and auth/rate-limiting are intentionally out of scope for this MVP.
