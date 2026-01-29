"""Apify client service for Instagram scraping."""
import asyncio
from typing import Any, Dict, List, Optional, Tuple

from apify_client import ApifyClient

from app.core.config import settings
from app.models.schemas import JobType


class ApifyService:
    """Service for interacting with Apify Instagram Scraper API."""
    
    def __init__(self):
        self.client = ApifyClient(settings.apify_api_key)
        self.actor_id = settings.apify_actor_id
    
    def _build_actor_input(self, job_type: str, url: str, results_limit: int) -> Dict[str, Any]:
        """Build input configuration for Apify actor."""
        # Map job type to Apify results type
        results_type_map = {
            JobType.POST.value: "posts",
            JobType.PROFILE.value: "posts",
            JobType.HASHTAG.value: "posts",
            JobType.COMMENTS.value: "comments"
        }
        
        return {
            "directUrls": [url],
            "resultsType": results_type_map.get(job_type, "posts"),
            "resultsLimit": min(results_limit, settings.max_results_limit),
            "maxRequestRetries": 3
        }
    
    async def start_job(self, job_type: str, url: str, results_limit: int = 100) -> str:
        """Start a new scraping job on Apify and return the run ID."""
        actor_input = self._build_actor_input(job_type, url, results_limit)
        loop = asyncio.get_event_loop()
        
        try:
            run = await asyncio.wait_for(
                loop.run_in_executor(
                    None,
                    lambda: self.client.actor(self.actor_id).call(
                        run_input=actor_input,
                        timeout_secs=settings.max_scraping_timeout
                    )
                ),
                timeout=settings.max_scraping_timeout + 10
            )
            return run["id"]
        except asyncio.TimeoutError:
            raise Exception(f"Job timed out after {settings.max_scraping_timeout} seconds")
    
    async def _get_run_status(self, run_id: str) -> str:
        """Get the current status of a running job."""
        loop = asyncio.get_event_loop()
        run = await loop.run_in_executor(
            None,
            lambda: self.client.run(run_id).get()
        )
        return run.get("status", "UNKNOWN")
    
    async def _get_run_results(self, run_id: str, keyword: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fetch results from a completed job, optionally filtered by keyword."""
        loop = asyncio.get_event_loop()
        
        dataset_items = await loop.run_in_executor(
            None,
            lambda: list(self.client.dataset(
                self.client.run(run_id).get()["defaultDatasetId"]
            ).iterate_items())
        )
        
        # Filter by keyword if provided
        if keyword:
            keyword_lower = keyword.lower()
            return [
                item for item in dataset_items
                if keyword_lower in item.get("caption", "").lower()
                or keyword_lower in " ".join(item.get("hashtags", [])).lower()
            ]
        
        return dataset_items
    
    async def check_job_status(
        self, run_id: str, keyword: Optional[str] = None
    ) -> Tuple[str, Optional[List[Dict[str, Any]]], Optional[str]]:
        """
        Check job status and fetch results if completed.
        Returns: (status, results, error_message)
        """
        try:
            apify_status = await self._get_run_status(run_id)
            
            if apify_status == "SUCCEEDED":
                results = await self._get_run_results(run_id, keyword)
                return "completed", results, None
            elif apify_status in ["FAILED", "ABORTED", "TIMED-OUT"]:
                return "failed", None, f"Apify job {apify_status.lower()}"
            elif apify_status in ["RUNNING", "READY"]:
                return "running", None, None
            else:
                return "pending", None, None
        except Exception as e:
            return "failed", None, str(e)


# Singleton service instance
apify_service = ApifyService()
