"""Pydantic models for API request/response schemas."""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class StoryOut(BaseModel):
    id: str
    title: str
    description: str
    state: str
    assigned_to: Optional[str] = None
    story_points: Optional[float] = None


class GenerateRequest(BaseModel):
    story_id: str
    story_title: str
    story_description: str


class SecurityFinding(BaseModel):
    severity: str  # "high" | "medium" | "low"
    type: str  # "vulnerability" | "code_smell" | "performance"
    message: str
    line: Optional[int] = None
    remediation: Optional[str] = None


class DesignArtifacts(BaseModel):
    lld: str  # Low Level Design (Markdown)
    openapi: str  # OpenAPI spec (YAML)
    mermaid: str  # Mermaid diagram code


class ArtifactsRequest(BaseModel):
    run_id: int


class ArtifactsResponse(BaseModel):
    run_id: int
    artifacts: DesignArtifacts


class GenerateResponse(BaseModel):
    run_id: int
    generated_code: str
    file_path: str
    security_score: Optional[float] = None
    security_findings: Optional[List[SecurityFinding]] = None


class ApprovalRequest(BaseModel):
    run_id: int
    action: str  # "approve" | "reject"


class ApprovalResponse(BaseModel):
    run_id: int
    status: str
    github_branch: Optional[str] = None
    github_pr_url: Optional[str] = None


class PipelineRun(BaseModel):
    id: int
    ado_story_id: str
    ado_story_title: str
    status: str
    generated_code: Optional[str] = None
    github_branch: Optional[str] = None
    github_pr_url: Optional[str] = None
    security_score: Optional[float] = None
    security_findings: Optional[str] = None
    design_artifacts: Optional[str] = None
    approval_status: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class DashboardMetrics(BaseModel):
    stories_processed: int
    code_generated: int
    vulnerabilities_detected: int
    designs_generated: int
    approved: int
    rejected: int
    pending: int
