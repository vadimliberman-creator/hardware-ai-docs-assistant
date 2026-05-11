#!/usr/bin/env bash
# Example: query the running API for a component analysis.
#
# Prereqs:
#   1. The server is running locally:
#        uvicorn backend.main:app --reload --port 8000
#   2. ANTHROPIC_API_KEY is set in your .env (or use a mocked test instead).

set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"

echo "==> GET /health"
curl -sS "$BASE_URL/health" | jq .
echo

echo "==> POST /api/analyze"
curl -sS -X POST "$BASE_URL/api/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "component_name": "GENERIC-MCU-7T",
    "query": "What is the recommended operating voltage range and package?"
  }' | jq .
