"""Anthropic client wrapper and prompt builder.

The client is initialized once at import time using settings from `config`.
Tests patch `backend.services.claude_client.anthropic_client.messages.create`.
"""
from anthropic import AsyncAnthropic

from backend.config import settings

anthropic_client = AsyncAnthropic(api_key=settings.anthropic_api_key)


def build_prompt(component_name: str, query: str) -> str:
    """Build the structured extraction prompt sent to Claude.

    Output schema is enforced via instructions; the response is parsed as JSON
    by the caller.
    """
    return f"""You are a senior hardware engineering AI.
Analyze the following component and user query.
Return ONLY a raw JSON object with no markdown fences, structured exactly like this:
{{
  "vcc_max": "voltage string or N/A",
  "operating_temp": "temp string or N/A",
  "package_type": "package string or N/A",
  "summary": "1 sentence summary addressing the query"
}}

Component: {component_name}
Query: {query}
"""
