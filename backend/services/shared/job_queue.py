"""
Job Queue Service
Background job queue for async execution using FastAPI BackgroundTasks.

Features:
- Non-blocking execution for long-running queries
- Job status tracking
- Automatic cleanup of completed jobs
- Retry support with exponential backoff

Implementation:
- Uses in-memory queue for development (can be upgraded to Celery/RQ for production)
- Integrates with AgentExecution model for status tracking
- Supports async/await patterns
"""

import logging
import asyncio
import uuid
from typing import Dict, Any, Optional, Callable
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class JobStatus(str, Enum):
    """Job execution status."""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Job:
    """Represents a background job."""

    def __init__(
        self,
        job_id: str,
        task_func: Callable,
        task_args: tuple = (),
        task_kwargs: Dict[str, Any] = None,
        max_retries: int = 3,
        retry_delay: int = 5
    ):
        self.job_id = job_id
        self.task_func = task_func
        self.task_args = task_args
        self.task_kwargs = task_kwargs or {}
        self.status = JobStatus.QUEUED
        self.result = None
        self.error = None
        self.created_at = datetime.utcnow()
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.retry_count = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert job to dictionary."""
        return {
            "job_id": self.job_id,
            "status": self.status,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries
        }


class JobQueueService:
    """
    In-memory job queue for background task execution.

    Production Note:
    - For production, replace with Celery, RQ, or AWS SQS
    - Current implementation is in-memory (lost on restart)
    - Suitable for development and single-instance deployments
    """

    def __init__(self):
        self.jobs: Dict[str, Job] = {}
        self._cleanup_task: Optional[asyncio.Task] = None
        self._cleanup_interval = 3600  # 1 hour
        self._job_retention = 86400  # 24 hours

    async def enqueue(
        self,
        task_func: Callable,
        task_args: tuple = (),
        task_kwargs: Dict[str, Any] = None,
        job_id: Optional[str] = None,
        max_retries: int = 3
    ) -> str:
        """
        Enqueue a task for background execution.

        Args:
            task_func: Async function to execute
            task_args: Positional arguments
            task_kwargs: Keyword arguments
            job_id: Optional job ID (generated if not provided)
            max_retries: Maximum retry attempts

        Returns:
            Job ID
        """
        if not job_id:
            job_id = str(uuid.uuid4())

        job = Job(
            job_id=job_id,
            task_func=task_func,
            task_args=task_args,
            task_kwargs=task_kwargs,
            max_retries=max_retries
        )

        self.jobs[job_id] = job

        logger.info(f"Enqueued job {job_id}")

        # Start execution in background
        asyncio.create_task(self._execute_job(job))

        return job_id

    async def _execute_job(self, job: Job):
        """
        Execute a job with retry logic.

        Args:
            job: Job to execute
        """
        job.status = JobStatus.RUNNING
        job.started_at = datetime.utcnow()

        logger.info(f"Starting job execution: {job.job_id}")

        while job.retry_count <= job.max_retries:
            try:
                # Execute task
                result = await job.task_func(*job.task_args, **job.task_kwargs)

                # Success
                job.status = JobStatus.COMPLETED
                job.result = result
                job.completed_at = datetime.utcnow()

                logger.info(
                    f"Job {job.job_id} completed successfully "
                    f"(duration: {(job.completed_at - job.started_at).total_seconds():.2f}s)"
                )
                return

            except asyncio.CancelledError:
                # Job was cancelled
                job.status = JobStatus.CANCELLED
                job.error = "Job cancelled"
                job.completed_at = datetime.utcnow()
                logger.warning(f"Job {job.job_id} cancelled")
                return

            except Exception as e:
                job.retry_count += 1

                if job.retry_count > job.max_retries:
                    # Max retries exhausted
                    job.status = JobStatus.FAILED
                    job.error = str(e)
                    job.completed_at = datetime.utcnow()

                    logger.error(
                        f"Job {job.job_id} failed after {job.max_retries} retries: {e}"
                    )
                    return
                else:
                    # Retry with exponential backoff
                    delay = job.retry_delay * (2 ** (job.retry_count - 1))

                    logger.warning(
                        f"Job {job.job_id} failed (attempt {job.retry_count}/{job.max_retries}), "
                        f"retrying in {delay}s: {e}"
                    )

                    await asyncio.sleep(delay)

    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get job status.

        Args:
            job_id: Job ID

        Returns:
            Job status dict or None if not found
        """
        job = self.jobs.get(job_id)
        if not job:
            return None

        return job.to_dict()

    def get_job(self, job_id: str) -> Optional[Job]:
        """
        Get job object.

        Args:
            job_id: Job ID

        Returns:
            Job object or None
        """
        return self.jobs.get(job_id)

    def cancel_job(self, job_id: str) -> bool:
        """
        Cancel a running job.

        Args:
            job_id: Job ID

        Returns:
            True if cancelled, False if not found or already completed
        """
        job = self.jobs.get(job_id)

        if not job:
            return False

        if job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
            return False

        job.status = JobStatus.CANCELLED
        job.error = "Cancelled by user"
        job.completed_at = datetime.utcnow()

        logger.info(f"Cancelled job {job_id}")

        return True

    async def start_cleanup_task(self):
        """Start periodic cleanup of old jobs."""
        if self._cleanup_task and not self._cleanup_task.done():
            return  # Already running

        self._cleanup_task = asyncio.create_task(self._cleanup_loop())
        logger.info("Started job cleanup task")

    async def _cleanup_loop(self):
        """Periodically clean up old completed jobs."""
        while True:
            try:
                await asyncio.sleep(self._cleanup_interval)
                self._cleanup_old_jobs()
            except asyncio.CancelledError:
                logger.info("Cleanup task cancelled")
                break
            except Exception as e:
                logger.error(f"Cleanup task error: {e}")

    def _cleanup_old_jobs(self):
        """Remove completed jobs older than retention period."""
        now = datetime.utcnow()
        retention_cutoff = now - timedelta(seconds=self._job_retention)

        jobs_to_remove = []

        for job_id, job in self.jobs.items():
            if job.completed_at and job.completed_at < retention_cutoff:
                jobs_to_remove.append(job_id)

        for job_id in jobs_to_remove:
            del self.jobs[job_id]

        if jobs_to_remove:
            logger.info(f"Cleaned up {len(jobs_to_remove)} old jobs")

    def get_queue_stats(self) -> Dict[str, Any]:
        """
        Get queue statistics.

        Returns:
            Queue stats dict
        """
        stats = {
            "total_jobs": len(self.jobs),
            "queued": 0,
            "running": 0,
            "completed": 0,
            "failed": 0,
            "cancelled": 0
        }

        for job in self.jobs.values():
            if job.status == JobStatus.QUEUED:
                stats["queued"] += 1
            elif job.status == JobStatus.RUNNING:
                stats["running"] += 1
            elif job.status == JobStatus.COMPLETED:
                stats["completed"] += 1
            elif job.status == JobStatus.FAILED:
                stats["failed"] += 1
            elif job.status == JobStatus.CANCELLED:
                stats["cancelled"] += 1

        return stats


# Global instance
job_queue_service = JobQueueService()
