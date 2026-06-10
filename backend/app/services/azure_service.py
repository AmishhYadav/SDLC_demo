"""Azure DevOps service client — fetches active sprint stories via WIQL."""

# pyrefly: ignore [missing-import]
import httpx
import base64
from typing import List, Dict, Any

from app.config import get_settings


async def get_active_stories() -> List[Dict[str, Any]]:
    """Fetch active user stories/issues from ADO's current sprint."""
    settings = get_settings()

    if not settings.ado_org or not settings.ado_project or not settings.ado_pat:
        raise ValueError("Azure DevOps credentials are not fully configured in the environment.")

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
            "WHERE [System.WorkItemType] IN ('User Story', 'Issue') "
            "AND [System.State] NOT IN ('Closed', 'Done', 'Removed') "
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
