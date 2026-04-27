"""
Smart Workflow Retry Engine.

Retries workflows on timeout, selector failure, navigation failure,
form validation rejection, and network error. Optionally rotates VPN
location between retries.
"""

from typing import List, Optional

from automation.workflow_runner import WorkflowResult, WorkflowRunner
from config.settings import CredentialEntry, VPNConfig, WorkflowConfig
from debug.debug_logger import DebugLogger
from vpn.vpn_manager import VPNManager


RETRYABLE_ERRORS = [
    "timeout",
    "Timeout",
    "selector",
    "Selector not found",
    "navigation",
    "Navigation",
    "net::ERR_",
    "NetworkError",
    "ERR_CONNECTION",
]


class RetryEngine:
    def __init__(
        self,
        runner: WorkflowRunner,
        logger: DebugLogger,
        vpn_manager: Optional[VPNManager] = None,
    ) -> None:
        self._runner = runner
        self._logger = logger
        self._vpn = vpn_manager

    def _is_retryable(self, error: Optional[str]) -> bool:
        if not error:
            return False
        return any(token in error for token in RETRYABLE_ERRORS)

    async def run_with_retry(
        self,
        workflow: WorkflowConfig,
        profile_id: str,
        credential: Optional[CredentialEntry] = None,
        vpn_config: Optional[VPNConfig] = None,
    ) -> WorkflowResult:
        max_retries = workflow.max_retries
        last_result: Optional[WorkflowResult] = None

        for attempt in range(max_retries + 1):
            if attempt > 0:
                self._logger.log("retry_started", "info", extra={
                    "profile_id": profile_id,
                    "attempt": attempt,
                })
                self._logger.log("retry_attempt_number", "info", extra={
                    "attempt": attempt,
                    "max_retries": max_retries,
                })

                if self._vpn and vpn_config and vpn_config.enabled and vpn_config.locations:
                    await self._vpn.rotate(vpn_config.provider, vpn_config.locations)

            result = await self._runner.run(workflow, profile_id, credential)
            last_result = result
            result.retries_used = attempt

            if result.success:
                if attempt > 0:
                    self._logger.log("retry_success", "success", extra={"attempt": attempt})
                return result

            if result.captcha_detected:
                return result

            if not self._is_retryable(result.error):
                if attempt > 0:
                    self._logger.log("retry_failed", "failed", extra={
                        "reason": "non-retryable error",
                        "error": result.error,
                    })
                return result

        if last_result:
            self._logger.log("retry_failed", "failed", extra={
                "reason": "max retries exhausted",
                "attempts": max_retries + 1,
            })
            return last_result

        empty = WorkflowResult(profile_id)
        empty.error = "No attempts made"
        return empty
