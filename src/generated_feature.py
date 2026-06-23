from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

router = APIRouter()

class ActivityItem(BaseModel):
    id: int
    user: str
    action: str
    resource: str
    timestamp: datetime
    details: Optional[str] = None

class RecentActivityResponse(BaseModel):
    activities: List[ActivityItem]
    count: int

# In-memory storage for recent activities (in production, use a database)
recent_activities: List[ActivityItem] = [
    ActivityItem(
        id=1,
        user="alice",
        action="created",
        resource="project",
        timestamp=datetime.now(),
        details="Created new project 'Alpha'"
    ),
    ActivityItem(
        id=2,
        user="bob",
        action="updated",
        resource="task",
        timestamp=datetime.now(),
        details="Updated task 'Fix login bug'"
    ),
    ActivityItem(
        id=3,
        user="charlie",
        action="deleted",
        resource="file",
        timestamp=datetime.now(),
        details="Deleted outdated document 'draft_v1.pdf'"
    ),
    ActivityItem(
        id=4,
        user="alice",
        action="commented",
        resource="pull_request",
        timestamp=datetime.now(),
        details="Reviewed PR #45: Added unit tests"
    ),
    ActivityItem(
        id=5,
        user="diana",
        action="approved",
        resource="deployment",
        timestamp=datetime.now(),
        details="Approved deployment to staging"
    ),
]

@router.get("/dashboard/recent-activity", response_model=RecentActivityResponse)
async def get_recent_activity(limit: int = 5):
    """
    Retrieve the most recent activity items for the right-side menu bar on the dashboard.
    Returns up to 'limit' recent activities, ordered by timestamp descending.
    """
    if limit < 1:
        raise HTTPException(status_code=400, detail="Limit must be at least 1")
    if limit > 100:
        raise HTTPException(status_code=400, detail="Limit cannot exceed 100")

    # Sort by timestamp descending and take the latest 'limit' items
    sorted_activities = sorted(recent_activities, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    return RecentActivityResponse(
        activities=sorted_activities,
        count=len(sorted_activities)
    )