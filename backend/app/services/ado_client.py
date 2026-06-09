"""Azure DevOps service client — fetches active sprint stories via WIQL."""

import httpx
import base64
from typing import List, Dict, Any

from app.config import get_settings


MOCK_STORIES = [
    {
        "id": "1001",
        "title": "Add user authentication endpoint",
        "description": "As a developer, I want to create a /login endpoint that accepts username/password and returns a JWT token so that the frontend can authenticate users.",
        "state": "Active",
        "assigned_to": "Alice Chen",
        "story_points": 5.0,
    },
    {
        "id": "1002",
        "title": "Implement product search API",
        "description": "As a user, I want to search products by name and category so that I can quickly find what I need. The API should support pagination and return results sorted by relevance.",
        "state": "Active",
        "assigned_to": "Bob Martinez",
        "story_points": 8.0,
    },
    {
        "id": "1003",
        "title": "Create order summary component",
        "description": "As a customer, I want to see an order summary with itemized prices, tax calculation, and shipping costs before checkout so I can review my purchase.",
        "state": "Active",
        "assigned_to": "Charlie Kim",
        "story_points": 3.0,
    },
    {
        "id": "1004",
        "title": "Build notification service",
        "description": "As a user, I want to receive email and in-app notifications when my order status changes so I stay informed about my deliveries.",
        "state": "Active",
        "assigned_to": None,
        "story_points": 5.0,
    },
]


async def get_active_stories() -> List[Dict[str, Any]]:
    """Fetch active user stories from ADO's current sprint, or return mocks."""
    settings = get_settings()

    if settings.mock_mode or not settings.ado_pat:
        return MOCK_STORIES

    # Real ADO integration via WIQL
    base_url = f"https://dev.azure.com/{settings.ado_org}/{settings.ado_project}/_apis"
    auth_token = base64.b64encode(f":{settings.ado_pat}".encode()).decode()
    headers = {
        "Authorization": f"Basic {auth_token}",
        "Content-Type": "application/json",
    }

    wiql_query = {
        "query": (
            "SELECT [System.Id], [System.Title], [System.Description], "
            "[System.State], [System.AssignedTo], [Microsoft.VSTS.Scheduling.StoryPoints] "
            "FROM WorkItems "
            "WHERE [System.WorkItemType] = 'User Story' "
            "AND [System.State] = 'Active' "
            "AND [System.IterationPath] = @CurrentIteration "
            "ORDER BY [System.ChangedDate] DESC"
        )
    }

    async with httpx.AsyncClient() as client:
        # Run the WIQL query to get work item IDs
        wiql_resp = await client.post(
            f"{base_url}/wit/wiql?api-version=7.0",
            json=wiql_query,
            headers=headers,
        )
        wiql_resp.raise_for_status()
        work_item_ids = [wi["id"] for wi in wiql_resp.json().get("workItems", [])]

        if not work_item_ids:
            return []

        # Fetch full work item details
        ids_str = ",".join(str(i) for i in work_item_ids[:20])
        items_resp = await client.get(
            f"{base_url}/wit/workitems?ids={ids_str}&$expand=all&api-version=7.0",
            headers=headers,
        )
        items_resp.raise_for_status()

        stories = []
        for item in items_resp.json().get("value", []):
            fields = item.get("fields", {})
            assigned = fields.get("System.AssignedTo", {})
            stories.append({
                "id": str(item["id"]),
                "title": fields.get("System.Title", ""),
                "description": fields.get("System.Description", ""),
                "state": fields.get("System.State", ""),
                "assigned_to": assigned.get("displayName") if isinstance(assigned, dict) else None,
                "story_points": fields.get("Microsoft.VSTS.Scheduling.StoryPoints"),
            })
        return stories
