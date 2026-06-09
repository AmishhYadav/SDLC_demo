"""AI Generator service — LiteLLM abstraction with mock mode toggle."""

import asyncio
from typing import Dict

from app.config import get_settings


MOCK_CODE_TEMPLATES: Dict[str, str] = {
    "default": '''"""Auto-generated implementation for the requested feature."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter()


class ItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float


class ItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float


# In-memory store for demo
_items: List[dict] = []
_counter = 0


@router.post("/items", response_model=ItemResponse, status_code=201)
async def create_item(item: ItemCreate):
    """Create a new item."""
    global _counter
    _counter += 1
    new_item = {"id": _counter, **item.model_dump()}
    _items.append(new_item)
    return new_item


@router.get("/items", response_model=List[ItemResponse])
async def list_items(skip: int = 0, limit: int = 20):
    """List all items with pagination."""
    return _items[skip : skip + limit]


@router.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int):
    """Get a single item by ID."""
    for item in _items:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")
''',
}

SYSTEM_PROMPT = (
    "You are an expert software engineer. Given a user story, generate the exact "
    "implementation code. Output ONLY valid Python code with no markdown formatting, "
    "no conversational text, and no code fences. The code must be production-ready, "
    "well-documented with docstrings, and follow PEP 8."
)


async def generate_code(story_title: str, story_description: str) -> Dict[str, str]:
    """Generate implementation code from a user story.

    Returns dict with 'code' and 'file_path' keys.
    """
    settings = get_settings()

    if settings.mock_mode:
        # Simulate a brief delay for realism in the demo
        await asyncio.sleep(1.5)
        return {
            "code": MOCK_CODE_TEMPLATES["default"],
            "file_path": f"src/features/{_slugify(story_title)}.py",
        }

    # Real LiteLLM call
    import litellm

    # Set API keys based on provider
    import os
    if settings.ai_provider == "claude" and settings.anthropic_api_key:
        os.environ["ANTHROPIC_API_KEY"] = settings.anthropic_api_key
    elif settings.ai_provider == "openai" and settings.openai_api_key:
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    elif settings.ai_provider == "gemini" and settings.gemini_api_key:
        os.environ["GEMINI_API_KEY"] = settings.gemini_api_key

    user_prompt = (
        f"User Story: {story_title}\n\n"
        f"Description: {story_description}\n\n"
        f"Generate a complete Python implementation for this user story. "
        f"Include all necessary imports, classes, functions, and error handling."
    )

    response = await litellm.acompletion(
        model=settings.ai_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=4096,
    )

    generated = response.choices[0].message.content
    return {
        "code": generated,
        "file_path": f"src/features/{_slugify(story_title)}.py",
    }


def _slugify(text: str) -> str:
    """Convert text to a file-safe slug."""
    import re
    slug = text.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "_", slug)
    return slug[:60]
