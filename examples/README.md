# Examples

This folder contains a self-contained walkthrough so reviewers can understand
the API contract without running any code.

| File | Purpose |
|---|---|
| `sample_datasheet_excerpt.txt` | Synthetic datasheet excerpt for a fictional MCU. No copyrighted material. |
| `sample_output.json` | The shape of `POST /api/analyze` response when Claude returns valid JSON. |
| `curl_example.sh` | One-liner to hit `/health` and `/api/analyze` against a local server. |

## Running the example end-to-end

```bash
# 1. Start the API
uvicorn backend.main:app --reload --port 8000

# 2. In a second terminal, run the curl example
bash examples/curl_example.sh
```

> The current implementation does **not** ingest the `.txt` file directly — it
> passes the component name + query to Claude. PDF/text ingestion is on the
> [roadmap](../README.md#roadmap).
