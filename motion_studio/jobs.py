"""Thread-safe background job runner with live logs and JSON persistence."""

from __future__ import annotations

import threading
import time
import traceback
import uuid
from typing import Any, Callable

from .config import JOBS_FILE, read_json, write_json


class JobManager:
    """Execute render/TTS/Whisper/FFmpeg/AI tasks asynchronously and persist history."""

    def __init__(self, max_history: int = 80) -> None:
        self._lock = threading.Lock()
        self._max_history = max_history
        stored = read_json(JOBS_FILE, [])
        self._jobs: dict[str, dict[str, Any]] = {}
        if isinstance(stored, list):
            for record in stored[-max_history:]:
                if isinstance(record, dict) and "id" in record:
                    # Mark jobs left running from a previous process as interrupted.
                    if record.get("status") in ("queued", "running"):
                        record["status"] = "failed"
                        record["error"] = "Server restarted before job completed."
                    self._jobs[record["id"]] = record

    def _persist(self) -> None:
        ordered = sorted(self._jobs.values(), key=lambda j: j.get("created_at", 0.0))
        if len(ordered) > self._max_history:
            ordered = ordered[-self._max_history :]
            self._jobs = {j["id"]: j for j in ordered}
        write_json(JOBS_FILE, ordered)

    def submit(
        self,
        job_type: str,
        title: str,
        worker: Callable[[Callable[[str, int | None], None]], dict[str, Any]],
        meta: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Queue a background task and immediately return its initial job record."""
        job_id = f"{job_type}-{uuid.uuid4().hex[:8]}"
        record: dict[str, Any] = {
            "id": job_id,
            "type": job_type,
            "title": title,
            "status": "queued",
            "progress": 0,
            "message": "Queued",
            "logs": [],
            "meta": meta or {},
            "result": None,
            "error": None,
            "created_at": time.time(),
            "updated_at": time.time(),
            "finished_at": None,
        }
        with self._lock:
            self._jobs[job_id] = record
            self._persist()

        def log_fn(message: str, progress: int | None = None) -> None:
            stamp = time.strftime("%H:%M:%S")
            with self._lock:
                job = self._jobs.get(job_id)
                if not job:
                    return
                job["message"] = message
                if progress is not None:
                    job["progress"] = max(0, min(100, int(progress)))
                job["logs"].append(f"[{stamp}] {message}")
                if len(job["logs"]) > 200:
                    job["logs"] = job["logs"][-200:]
                job["updated_at"] = time.time()

        def run() -> None:
            with self._lock:
                job = self._jobs[job_id]
                job["status"] = "running"
                job["progress"] = 5
                job["updated_at"] = time.time()
                self._persist()
            log_fn("Job started.", 5)
            try:
                result = worker(log_fn)
                with self._lock:
                    job = self._jobs[job_id]
                    job["status"] = "completed"
                    job["progress"] = 100
                    job["message"] = "Completed"
                    job["result"] = result
                    job["finished_at"] = time.time()
                    job["updated_at"] = time.time()
                    self._persist()
            except Exception as exc:
                tb = traceback.format_exc(limit=4)
                with self._lock:
                    job = self._jobs[job_id]
                    job["status"] = "failed"
                    job["error"] = f"{exc}\n{tb}".strip()
                    job["message"] = str(exc)
                    job["logs"].append(f"[ERROR] {exc}")
                    job["finished_at"] = time.time()
                    job["updated_at"] = time.time()
                    self._persist()

        thread = threading.Thread(target=run, name=job_id, daemon=True)
        thread.start()
        return self.get(job_id) or record

    def get(self, job_id: str) -> dict[str, Any] | None:
        """Return a snapshot copy of a single job record."""
        with self._lock:
            job = self._jobs.get(job_id)
            return dict(job) if job else None

    def delete(self, job_id: str) -> tuple[bool, str]:
        """Remove a finished job record from memory and jobs.json.

        Blocks deletion while queued/running so background worker threads never
        hit a missing dictionary key when persisting completion status.
        """
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return False, "not_found"
            if job.get("status") in ("queued", "running"):
                return False, "active"
            del self._jobs[job_id]
            self._persist()
            return True, "deleted"

    def list_recent(self, limit: int = 30) -> list[dict[str, Any]]:
        """Return most recent jobs ordered newest first."""
        with self._lock:
            ordered = sorted(
                self._jobs.values(),
                key=lambda j: j.get("created_at", 0.0),
                reverse=True,
            )
            return [dict(item) for item in ordered[:limit]]


job_manager = JobManager()
