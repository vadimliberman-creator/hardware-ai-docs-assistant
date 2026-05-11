# Hardware-AI Docs Assistant

![CI Status](https://github.com/vadimliberman-creator/hardware-ai-docs-assistant/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-async-009688)
![Status](https://img.shields.io/badge/status-MVP-orange)

> **Status:** MVP / portfolio demo. The API contract, observability stack, and CI
> pipeline are real. Datasheet PDF ingestion is on the roadmap — today the API
> queries Claude directly with a structured prompt. No API keys are exposed in
> this repository.

A FastAPI backend that wraps Claude in a typed, observable interface for
extracting engineering data (voltage, temperature, package, summary) about
hardware components — built by a hardware engineer for hardware engineering
workflows.

---

## Architecture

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

See [`docs/architecture.md`](docs/architecture.md) for the module layout and design notes.

## Key features

- **Typed extraction** — Pydantic enforces request/response shape; Claude is
  prompted to return strict JSON, parsed server-side.
- **Async I/O** — `AsyncAnthropic` + FastAPI keep the event loop free during
  LLM calls.
- **Production-grade patterns** — Prometheus counters + histograms per route,
  GitHub Actions CI, explicit 4xx/5xx mapping, env-driven settings, no
  hard-coded secrets.
- **Swappable model** — `ANTHROPIC_MODEL` is an env var; no code change to
  move between Claude versions.

## Project layout

```
backend/
├── main.py              # app factory
├── config.py            # env settings
├── metrics.py           # Prometheus
├── models/analysis.py   # request/response schemas
├── routers/             # health + analyze
└── services/            # AsyncAnthropic wrapper
tests/                   # pytest, mocked SDK
examples/                # sample input/output + curl walkthrough
docs/                    # architecture
.github/workflows/ci.yml # pytest on push/PR
```

## Quick start

```bash
git clone https://github.com/vadimliberman-creator/hardware-ai-docs-assistant.git
cd hardware-ai-docs-assistant
cp .env.example .env   # then edit ANTHROPIC_API_KEY

pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --port 8000
```

Open the interactive docs at <http://localhost:8000/docs> and metrics at
<http://localhost:8000/metrics>.

A reproducible end-to-end walkthrough lives in [`examples/`](examples/README.md).

## Testing

```bash
export PYTHONPATH=$PYTHONPATH:$(pwd)
pytest tests/ -v
```

Tests mock the Anthropic SDK at the call boundary, so CI runs offline.

## Roadmap

| Phase | Scope | Status |
|---|---|---|
| **1. MVP API** | FastAPI + Pydantic + Claude wrapper, metrics, CI | ✅ Done |
| **2. PDF ingestion** | Parse uploaded datasheets via `pdfplumber`, chunk by section | 🚧 Next |
| **3. RAG** | Embed chunks into a vector DB (Chroma/Qdrant), retrieve before prompting | 📋 Planned |
| **4. Multi-agent extraction** | Tool-using agent loop for cross-checking specs against multiple sections | 📋 Planned |
| **5. Hardening** | API auth, rate limiting, structured logs, Grafana dashboard | 📋 Planned |

## Why this exists

I'm a hardware engineer who spends real hours scanning datasheets for the same
half-dozen parameters. This project is the scaffold for automating that —
starting with a clean async API surface so the AI/RAG work can plug in on top
without redesigning the boundary.

## Security

See [SECURITY.md](SECURITY.md) for reporting. This is a public showcase
repository — **do not commit proprietary datasheets or real API keys.**
