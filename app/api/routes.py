"""API routes for Instagram scraping."""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.models.database import get_db, Job
from app.models.schemas import (
    ScrapeRequest, ScrapeResponse, JobDetail, JobSummary,
    JobListResponse, DownloadFormat, JobStatus
)
from app.services.apify_service import apify_service
from app.utils.export import export_to_json

router = APIRouter(prefix="/api", tags=["scraping"])


@router.post("/scrape", response_model=ScrapeResponse)
async def create_scrape_job(request: ScrapeRequest, db: Session = Depends(get_db)):
    """Create a new Instagram scraping job."""
    try:
        apify_run_id = await apify_service.start_job(
            job_type=request.type.value,
            url=request.url,
            results_limit=request.results_limit
        )
        
        job = Job(
            job_type=request.type.value,
            input_url=request.url,
            keyword=request.keyword,
            status=JobStatus.RUNNING.value,
            apify_run_id=apify_run_id
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        
        return ScrapeResponse(
            job_id=job.id,
            status=JobStatus.RUNNING,
            message="Job submitted successfully"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create job: {str(e)}")


@router.get("/jobs/{job_id}", response_model=JobDetail)
async def get_job_status(job_id: str, db: Session = Depends(get_db)):
    """Get job status and details."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Update status if job is still running
    if job.status in [JobStatus.PENDING.value, JobStatus.RUNNING.value] and job.apify_run_id:
        try:
            status, results, error = await apify_service.check_job_status(
                run_id=job.apify_run_id,
                keyword=job.keyword
            )
            job.status = status
            
            if status == JobStatus.COMPLETED.value:
                job.completed_at = datetime.utcnow()
                # Format comments data for cleaner output
                if job.job_type == "comments" and results:
                    job.result_data = [
                        {"username": item.get("ownerUsername"), "comment": item.get("text", "")}
                        for item in results
                    ]
                else:
                    job.result_data = results
            elif status == JobStatus.FAILED.value:
                job.error_message = error
                job.completed_at = datetime.utcnow()
            
            db.commit()
            db.refresh(job)
        except Exception:
            pass  # Keep existing status on error
    
    return JobDetail.model_validate(job)


@router.get("/jobs/{job_id}/download")
async def download_job_results(
    job_id: str,
    db: Session = Depends(get_db)
):
    """Download job results in JSON format."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status != JobStatus.COMPLETED.value:
        raise HTTPException(status_code=400, detail=f"Job not completed. Status: {job.status}")
    
    if not job.result_data:
        raise HTTPException(status_code=404, detail="No results available")
    
    content = export_to_json(job.result_data)
    
    return Response(
        content=content,
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename=job_{job_id}.json"}
    )


@router.get("/jobs", response_model=JobListResponse)
async def list_jobs(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    """List all scraping jobs with pagination."""
    total = db.query(Job).count()
    jobs = db.query(Job).order_by(Job.created_at.desc()).limit(limit).offset(offset).all()
    return JobListResponse(
        total=total,
        jobs=[JobSummary.model_validate(job) for job in jobs]
    )


@router.delete("/jobs/{job_id}")
async def delete_job(job_id: str, db: Session = Depends(get_db)):
    """Delete a job from the database."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    db.delete(job)
    db.commit()
    return {"message": "Job deleted successfully"}
