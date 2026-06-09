"""Routes for AI code generation and approval workflow."""

import json
from fastapi import APIRouter, HTTPException
from app.models.schemas import (
    GenerateRequest,
    GenerateResponse,
    ApprovalRequest,
    ApprovalResponse,
    PipelineRun,
)
from app.services.ai_generator import generate_code
from app.services.github_client import create_branch_and_pr
from app.database import get_db

router = APIRouter()


@router.post("/", response_model=GenerateResponse)
async def generate(req: GenerateRequest):
    """Generate implementation code for a user story."""
    result = await generate_code(req.story_title, req.story_description)

    # Save to database
    async for db in get_db():
        cursor = await db.execute(
            """INSERT INTO pipeline_runs
               (ado_story_id, ado_story_title, status, generated_code)
               VALUES (?, ?, 'generated', ?)""",
            (req.story_id, req.story_title, result["code"]),
        )
        await db.commit()
        run_id = cursor.lastrowid

    return GenerateResponse(
        run_id=run_id,
        generated_code=result["code"],
        file_path=result["file_path"],
    )


@router.post("/approve", response_model=ApprovalResponse)
async def approve(req: ApprovalRequest):
    """Approve or reject generated code."""
    async for db in get_db():
        row = await db.execute(
            "SELECT * FROM pipeline_runs WHERE id = ?", (req.run_id,)
        )
        run = await row.fetchone()

        if not run:
            raise HTTPException(status_code=404, detail="Pipeline run not found")

        if req.action == "approve":
            # Create GitHub branch and Draft PR
            pr_result = create_branch_and_pr(
                story_id=run["ado_story_id"],
                story_title=run["ado_story_title"],
                generated_code=run["generated_code"],
            )
            await db.execute(
                """UPDATE pipeline_runs
                   SET status = 'approved', approval_status = 'approved',
                       github_branch = ?, github_pr_url = ?,
                       updated_at = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (pr_result["branch"], pr_result["pr_url"], req.run_id),
            )
            await db.commit()
            return ApprovalResponse(
                run_id=req.run_id,
                status="approved",
                github_branch=pr_result["branch"],
                github_pr_url=pr_result["pr_url"],
            )
        else:
            await db.execute(
                """UPDATE pipeline_runs
                   SET status = 'rejected', approval_status = 'rejected',
                       updated_at = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (req.run_id,),
            )
            await db.commit()
            return ApprovalResponse(run_id=req.run_id, status="rejected")


@router.get("/runs", response_model=list[PipelineRun])
async def list_runs():
    """List all pipeline runs."""
    async for db in get_db():
        cursor = await db.execute(
            "SELECT * FROM pipeline_runs ORDER BY created_at DESC"
        )
        rows = await cursor.fetchall()
        return [
            PipelineRun(
                id=r["id"],
                ado_story_id=r["ado_story_id"],
                ado_story_title=r["ado_story_title"],
                status=r["status"],
                generated_code=r["generated_code"],
                github_branch=r["github_branch"],
                github_pr_url=r["github_pr_url"],
                security_score=r["security_score"],
                security_findings=r["security_findings"],
                design_artifacts=r["design_artifacts"],
                approval_status=r["approval_status"],
                created_at=r["created_at"],
                updated_at=r["updated_at"],
            )
            for r in rows
        ]
