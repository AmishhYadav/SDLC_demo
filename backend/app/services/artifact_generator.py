"""AI Design Artifact Generator — produces LLD, OpenAPI specs, and Mermaid diagrams from generated code."""

import asyncio
import json
from typing import Dict, Any

from app.config import get_settings


MOCK_LLD = """# Low Level Design: Feature Module

## Overview
This module implements the requested feature as a RESTful API service with full CRUD operations.

## Components

### 1. Data Model Layer
- **ItemCreate** — Pydantic model for input validation (name, description, price)
- **ItemResponse** — Pydantic model for API response serialization

### 2. API Layer (FastAPI Router)
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/items` | POST | Create a new item |
| `/items` | GET | List items with pagination |
| `/items/{id}` | GET | Retrieve item by ID |

### 3. Storage Layer
- In-memory list store for demo purposes
- Thread-safety considerations noted for production

## Data Flow
1. Client sends HTTP request → FastAPI router
2. Router validates input via Pydantic schema
3. Business logic executes against storage layer
4. Response serialized and returned

## Error Handling
- 404 for missing resources
- 422 for validation failures (automatic via Pydantic)
"""

MOCK_OPENAPI = """openapi: "3.0.3"
info:
  title: Feature Module API
  version: "1.0.0"
  description: Auto-generated OpenAPI spec for the feature module.
paths:
  /items:
    post:
      summary: Create a new item
      operationId: createItem
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/ItemCreate"
      responses:
        "201":
          description: Item created
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/ItemResponse"
    get:
      summary: List all items
      operationId: listItems
      parameters:
        - name: skip
          in: query
          schema:
            type: integer
            default: 0
        - name: limit
          in: query
          schema:
            type: integer
            default: 20
      responses:
        "200":
          description: List of items
          content:
            application/json:
              schema:
                type: array
                items:
                  $ref: "#/components/schemas/ItemResponse"
  /items/{item_id}:
    get:
      summary: Get item by ID
      operationId: getItem
      parameters:
        - name: item_id
          in: path
          required: true
          schema:
            type: integer
      responses:
        "200":
          description: Item details
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/ItemResponse"
        "404":
          description: Item not found
components:
  schemas:
    ItemCreate:
      type: object
      required: [name, price]
      properties:
        name:
          type: string
        description:
          type: string
          nullable: true
        price:
          type: number
          format: float
    ItemResponse:
      type: object
      properties:
        id:
          type: integer
        name:
          type: string
        description:
          type: string
          nullable: true
        price:
          type: number
          format: float
"""

MOCK_MERMAID = """sequenceDiagram
    participant Client
    participant FastAPI
    participant Validator
    participant Storage

    Client->>FastAPI: POST /items (JSON body)
    FastAPI->>Validator: Validate ItemCreate schema
    Validator-->>FastAPI: Validated model
    FastAPI->>Storage: Append to items list
    Storage-->>FastAPI: New item with ID
    FastAPI-->>Client: 201 ItemResponse

    Client->>FastAPI: GET /items?skip=0&limit=20
    FastAPI->>Storage: Slice items[skip:skip+limit]
    Storage-->>FastAPI: Item list
    FastAPI-->>Client: 200 [ItemResponse]

    Client->>FastAPI: GET /items/42
    FastAPI->>Storage: Linear search by ID
    alt Found
        Storage-->>FastAPI: Item data
        FastAPI-->>Client: 200 ItemResponse
    else Not Found
        Storage-->>FastAPI: null
        FastAPI-->>Client: 404 Not Found
    end
"""

ARTIFACT_SYSTEM_PROMPT = (
    "You are an expert software architect. Given the source code for a feature, generate three design artifacts:\n\n"
    "1. **LLD (Low Level Design)** — A Markdown document describing the module's components, data models, "
    "API endpoints, data flow, and error handling. Include a table for endpoints.\n\n"
    "2. **OpenAPI Spec** — A valid OpenAPI 3.0.3 YAML specification for the endpoints in the code.\n\n"
    "3. **Mermaid Diagram** — A Mermaid sequence diagram showing the request flow through the system.\n\n"
    "Return a JSON object with this exact structure:\n"
    '{\n'
    '  "lld": "<markdown string>",\n'
    '  "openapi": "<yaml string>",\n'
    '  "mermaid": "<mermaid diagram string without ```mermaid fences>"\n'
    '}\n\n'
    "Output ONLY valid JSON. No markdown, no commentary."
)


async def generate_artifacts(story_title: str, code: str) -> Dict[str, Any]:
    """Generate design artifacts (LLD, OpenAPI, Mermaid) from generated code.

    Returns dict with 'lld', 'openapi', and 'mermaid' keys.
    """
    settings = get_settings()

    if settings.mock_mode:
        # Simulate a brief delay for realism in the demo
        await asyncio.sleep(1.5)
        return {
            "lld": MOCK_LLD,
            "openapi": MOCK_OPENAPI,
            "mermaid": MOCK_MERMAID,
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
        f"Generate design artifacts for this feature code (story: {story_title}):\n\n"
        f"```python\n{code}\n```\n\n"
        "Produce an LLD, OpenAPI spec, and Mermaid sequence diagram."
    )

    response = await litellm.acompletion(
        model=settings.ai_model,
        messages=[
            {"role": "system", "content": ARTIFACT_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=4096,
    )

    raw = response.choices[0].message.content
    try:
        result = json.loads(raw)
        return {
            "lld": result.get("lld", ""),
            "openapi": result.get("openapi", ""),
            "mermaid": result.get("mermaid", ""),
        }
    except (json.JSONDecodeError, ValueError):
        return {
            "lld": "Error: AI returned unparseable output for LLD.",
            "openapi": "Error: AI returned unparseable output for OpenAPI spec.",
            "mermaid": "graph LR\n  A[Error] --> B[Unparseable AI output]",
        }
