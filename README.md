# Hardware-AI Docs Assistant 🤖📄

![CI Status](https://github.com/USERNAME/hardware-ai-docs-assistant/actions/workflows/ci.yml/badge.svg)

An Agentic AI backend designed to automate the extraction and analysis of engineering data from hardware component datasheets (e.g., FPGAs, Microcontrollers). 

Built to streamline the hardware engineering workflow by replacing manual PDF reading with autonomous AI parsing, instantly validating voltage levels, pinouts, and package types.

---

## 🏗️ Architecture

The system utilizes a scalable FastAPI backend with built-in production observability (Prometheus).

```mermaid
graph LR
    User[Engineer / UI] -->|Query + PDF| API(FastAPI Backend)
    
    subgraph Core System
        API -->|Extract| Parser[PDF Parser Agent]
        Parser -->|Context| LLM[LLM / LangChain]
    end
    
    LLM -->|Analysis| API
    API -->|JSON| User
    
    API -.->|Metrics| Prom[(Prometheus)]
    Prom -.-> Grafana[Grafana Dashboard]
```

## ✨ Key Features

1. **AI-Driven Data Extraction:** Parses hardware specifications and maps them to JSON models.
2. **Production-Ready API:** Built with FastAPI and Pydantic validation.
3. **Observability Built-in:** Native `/metrics` endpoint exposing Prometheus metrics (API latency, request counts).
4. **CI/CD Pipeline:** Fully automated testing via GitHub Actions.

## 🚀 Quick Start (Local Development)

### Prerequisites
- Python 3.11+
- (Optional) Docker

### Installation
```bash
# Clone the repository
git clone https://github.com/USERNAME/hardware-ai-docs-assistant.git
cd hardware-ai-docs-assistant

# Install dependencies
pip install -r backend/requirements.txt

# Run the server
uvicorn backend.main:app --reload --port 8000
```

### Try it out
The API exposes an interactive Swagger UI. Once the server is running, visit:
👉 **http://localhost:8000/docs**

Check the observability metrics:
👉 **http://localhost:8000/metrics**

## 🧪 Testing

This repository uses `pytest` for unit testing. Tests are automatically run on every push via GitHub Actions.

```bash
# Ensure PYTHONPATH is set so pytest can find the backend module
export PYTHONPATH=$PYTHONPATH:$(pwd)

# Run tests
pytest tests/ -v
```

## 🔒 Security
Please see [SECURITY.md](SECURITY.md) for reporting vulnerabilities. Note that this is a public showcase repository; do not commit actual proprietary hardware data or API keys.
