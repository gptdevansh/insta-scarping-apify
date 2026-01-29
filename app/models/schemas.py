"""Pydantic schemas for request and response validation."""
from datetime import datetime
from enum import Enum
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class JobType(str, Enum):
    """Supported Instagram scraping job types."""
    POST = "post"
    PROFILE = "profile"
    HASHTAG = "hashtag"
    COMMENTS = "comments"


class JobStatus(str, Enum):
    """Job execution status values."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class DownloadFormat(str, Enum):
    """Supported file download formats."""
    JSON = "json"


class ScrapeRequest(BaseModel):
    """Request schema for creating a scraping job."""
    type: JobType
    url: str
    keyword: Optional[str] = None
    results_limit: int = Field(100, ge=1, le=100)


class ScrapeResponse(BaseModel):
    """Response schema after creating a scraping job."""
    job_id: str
    status: JobStatus
    message: str


class JobDetail(BaseModel):
    """Complete job information."""
    id: str
    job_type: str
    input_url: str
    keyword: Optional[str] = None
    status: str
    apify_run_id: Optional[str] = None
    result_data: Optional[Any] = None
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class JobSummary(BaseModel):
    """Summary of a job for list views."""
    id: str
    job_type: str
    input_url: str
    status: str
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    """Paginated list of jobs."""
    total: int
    jobs: List[JobSummary]
