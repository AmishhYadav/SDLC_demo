"""AI Security Reviewer service — analyzes generated code for vulnerabilities, code smells, and performance issues."""

import asyncio
import json
from typing import Dict, Any, List

from app.config import get_settings


MOCK_FINDINGS: List[Dict[str, Any]] = [
    {
        "severity": "high",
        "type": "vulnerability",
        "message": "SQL injection risk: user input is concatenated directly into query string without parameterization.",
        "line": 23,
        "remediation": "Use parameterized queries or an ORM to prevent SQL injection.",
    },
    {
        "severity": "medium",
        "type": "code_smell",
        "message": "Global mutable state (_items list) is not thread-safe and will cause data races under concurrent requests.",
        "line": 33,
        "remediation": "Replace global state with a database or thread-safe data structure.",
    },
    {
        "severity": "low",
        "type": "performance",
        "message": "Linear search through list for item lookup. Consider using a dictionary for O(1) lookups.",
        "line": 56,
        "remediation": "Use a dict keyed by item ID for constant-time access.",
    },
    {
        "severity": "medium",
        "type": "vulnerability",
        "message": "No input validation on price field — negative values and NaN are accepted.",
        "line": 19,
        "remediation": "Add Pydantic validators to constrain price to positive finite numbers.",
    },
]

SECURITY_SYSTEM_PROMPT = (
    "You are an expert security reviewer. Analyze the provided code for:\n"
    "1. Security vulnerabilities (injection, auth issues, data exposure)\n"
    "2. Code smells (global state, poor error handling, tight coupling)\n"
    "3. Performance bugs (inefficient algorithms, memory leaks, N+1 queries)\n\n"
    "Return a JSON object with this exact structure:\n"
    '{\n'
    '  "score": <float 0.0-10.0 where 10 is perfect>,\n'
    '  "findings": [\n'
    '    {\n'
    '      "severity": "high" | "medium" | "low",\n'
    '      "type": "vulnerability" | "code_smell" | "performance",\n'
    '      "message": "<description of the issue>",\n'
    '      "line": <line number or null>,\n'
    '      "remediation": "<how to fix it>"\n'
    '    }\n'
    '  ]\n'
    '}\n\n'
    "Output ONLY valid JSON. No markdown, no commentary."
)


async def review_code(code: str, story_title: str = "") -> Dict[str, Any]:
    """Review generated code for security issues, code smells, and performance bugs.

    Returns dict with 'score' (float) and 'findings' (list of dicts).
    """
    settings = get_settings()

    if settings.mock_mode:
        # Simulate a brief delay for realism in the demo
        await asyncio.sleep(1.0)
        return {
            "score": 5.5,
            "findings": MOCK_FINDINGS,
        }

    # Real LiteLLM call
    import litellm
    import os

    if settings.ai_provider == "claude" and settings.anthropic_api_key:
        os.environ["ANTHROPIC_API_KEY"] = settings.anthropic_api_key
    elif settings.ai_provider == "openai" and settings.openai_api_key:
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    elif settings.ai_provider == "gemini" and settings.gemini_api_key:
        os.environ["GEMINI_API_KEY"] = settings.gemini_api_key

    user_prompt = (
        f"Review the following code generated for user story: {story_title}\n\n"
        f"```python\n{code}\n```\n\n"
        "Analyze for security vulnerabilities, code smells, and performance issues."
    )

    response = await litellm.acompletion(
        model=settings.ai_model,
        messages=[
            {"role": "system", "content": SECURITY_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.1,
        max_tokens=2048,
    )

    raw = response.choices[0].message.content
    try:
        result = json.loads(raw)
        return {
            "score": float(result.get("score", 0.0)),
            "findings": result.get("findings", []),
        }
    except (json.JSONDecodeError, ValueError):
        return {
            "score": 0.0,
            "findings": [
                {
                    "severity": "low",
                    "type": "code_smell",
                    "message": "Security review returned unparseable output.",
                    "line": None,
                    "remediation": "Re-run the security review.",
                }
            ],
        }
