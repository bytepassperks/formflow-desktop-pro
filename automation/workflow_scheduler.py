"""
Parallel Workflow Execution Engine.

Supports 1–5 simultaneous workflows with configurable concurrency.
Uses asyncio task pool with credential, workflow, and VPN location queues.
Round-robin scheduling.
"""

import asyncio
from typing import Any, Callable, Dict, List, Optional

from automation.profile_manager import ProfileManager
from automation.retry_engine import RetryEngine
from automation.workflow_runner import WorkflowResult, WorkflowRunner
from config.settings import CredentialEntry, SessionConfig, VPNConfig, WorkflowConfig
from debug.debug_logger import DebugLogger
from debug.network_snapshot import NetworkSnapshot
from debug.screenshot_manager import ScreenshotManager
from vpn.vpn_manager import VPNManager


class WorkflowScheduler:
    def __init__(
        self,
        config: SessionConfig,
        logger: DebugLogger,
        screenshot_mgr: ScreenshotManager,
        network_snap: NetworkSnapshot,
        profile_mgr: ProfileManager,
        vpn_manager: Optional[VPNManager] = None,
    ) -> None:
        self._config = config
        self._logger = logger
        self._screenshot_mgr = screenshot_mgr
        self._network_snap = network_snap
        self._profile_mgr = profile_mgr
        self._vpn = vpn_manager
        self._results: List[WorkflowResult] = []
        self._running = False
        self._cancelled = False
        self._progress_callback: Optional[Callable[[WorkflowResult], None]] = None

    def set_progress_callback(self, cb: Callable[[WorkflowResult], None]) -> None:
        self._progress_callback = cb

    async def execute_all(self) -> List[WorkflowResult]:
        self._running = True
        self._cancelled = False
        self._results = []

        max_parallel = min(max(self._config.max_parallel_runs, 1), 5)
        credentials = self._config.credentials or [CredentialEntry()]
        total_runs = len(credentials)

        profile_ids = self._profile_mgr.ensure_profiles(total_runs)

        semaphore = asyncio.Semaphore(max_parallel)
        tasks = []
        for i, cred in enumerate(credentials):
            pid = profile_ids[i] if i < len(profile_ids) else profile_ids[-1]
            tasks.append(self._run_one(semaphore, pid, cred))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        for r in results:
            if isinstance(r, WorkflowResult):
                self._results.append(r)
            elif isinstance(r, Exception):
                err_result = WorkflowResult("unknown")
                err_result.error = str(r)
                self._results.append(err_result)

        self._running = False
        return self._results

    async def _run_one(
        self,
        semaphore: asyncio.Semaphore,
        profile_id: str,
        credential: CredentialEntry,
    ) -> WorkflowResult:
        async with semaphore:
            if self._cancelled:
                r = WorkflowResult(profile_id)
                r.error = "Cancelled"
                return r

            runner = WorkflowRunner(
                logger=self._logger,
                screenshot_mgr=self._screenshot_mgr,
                network_snap=self._network_snap,
                profile_mgr=self._profile_mgr,
                headless=self._config.headless,
            )
            retry = RetryEngine(
                runner=runner,
                logger=self._logger,
                vpn_manager=self._vpn,
            )

            result = await retry.run_with_retry(
                workflow=self._config.workflow,
                profile_id=profile_id,
                credential=credential,
                vpn_config=self._config.vpn if self._config.vpn.enabled else None,
            )

            if self._progress_callback:
                try:
                    self._progress_callback(result)
                except Exception:
                    pass

            return result

    def cancel(self) -> None:
        self._cancelled = True

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def results(self) -> List[WorkflowResult]:
        return list(self._results)

    def get_summary(self) -> Dict[str, Any]:
        total = len(self._results)
        success = sum(1 for r in self._results if r.success)
        failed = sum(1 for r in self._results if not r.success and not r.captcha_detected)
        captcha = sum(1 for r in self._results if r.captcha_detected)
        return {
            "total": total,
            "success": success,
            "failed": failed,
            "captcha_blocked": captcha,
        }
