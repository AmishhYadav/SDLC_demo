"""Routes for dashboard metrics."""

from fastapi import APIRouter
from app.models.schemas import DashboardMetrics
from app.database import get_db

router = APIRouter()


@router.get("/metrics", response_model=DashboardMetrics)
async def get_metrics():
    """Get aggregated dashboard metrics."""
    async for db in get_db():
        # Stories processed (total runs)
        cur = await db.execute("SELECT COUNT(*) as c FROM pipeline_runs")
        total = (await cur.fetchone())["c"]

        # Code generated
        cur = await db.execute(
            "SELECT COUNT(*) as c FROM pipeline_runs WHERE generated_code IS NOT NULL"
        )
        code_gen = (await cur.fetchone())["c"]

        # Vulnerabilities (from security findings)
        cur = await db.execute(
            "SELECT COUNT(*) as c FROM pipeline_runs WHERE security_findings IS NOT NULL"
        )
        vulns = (await cur.fetchone())["c"]

        # Designs generated
        cur = await db.execute(
            "SELECT COUNT(*) as c FROM pipeline_runs WHERE design_artifacts IS NOT NULL"
        )
        designs = (await cur.fetchone())["c"]

        # Approval breakdown
        cur = await db.execute(
            "SELECT COUNT(*) as c FROM pipeline_runs WHERE approval_status = 'approved'"
        )
        approved = (await cur.fetchone())["c"]

        cur = await db.execute(
            "SELECT COUNT(*) as c FROM pipeline_runs WHERE approval_status = 'rejected'"
        )
        rejected = (await cur.fetchone())["c"]

        cur = await db.execute(
            "SELECT COUNT(*) as c FROM pipeline_runs WHERE approval_status = 'pending'"
        )
        pending = (await cur.fetchone())["c"]

        return DashboardMetrics(
            stories_processed=total,
            code_generated=code_gen,
            vulnerabilities_detected=vulns,
            designs_generated=designs,
            approved=approved,
            rejected=rejected,
            pending=pending,
        )
