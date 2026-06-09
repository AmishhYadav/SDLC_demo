"""Routes for Azure DevOps story listing."""

from fastapi import APIRouter
from typing import List

from app.models.schemas import StoryOut
from app.services.azure_service import get_active_stories

router = APIRouter()


@router.get("/", response_model=List[StoryOut])
async def list_stories():
    """Fetch active user stories from Azure DevOps (current sprint)."""
    raw = await get_active_stories()
    return [StoryOut(**s) for s in raw]
