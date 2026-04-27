"""
Core Workflow Runner — executes registration workflow steps inside a Playwright context.

Handles navigation, selector filling, clicking, waiting, and screenshot capture.
Integrates with CaptchaDetector, DebugLogger, and ScreenshotManager.
"""

import asyncio
from typing import Any, Dict, List, Optional

from playwright.async_api import async_playwright, Browser, BrowserContext, Page

from automation.captcha_detector import CaptchaDetector
from automation.environment_simulator import EnvironmentSimulator
from automation.profile_manager import ProfileManager
from config.settings import WorkflowConfig, WorkflowStep, CredentialEntry
from debug.debug_logger import DebugLogger
from debug.screenshot_manager import ScreenshotManager
from debug.network_snapshot import NetworkSnapshot


class WorkflowResult:
    def __init__(self, profile_id: str) -> None:
        self.profile_id = profile_id
        self.success: bool = False
        self.steps_completed: int = 0
        self.total_steps: int = 0
        self.error: Optional[str] = None
        self.captcha_detected: bool = False
        self.screenshots: List[str] = []
        self.retries_used: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "profile_id": self.profile_id,
            "success": self.success,
            "steps_completed": self.steps_completed,
            "total_steps": self.total_steps,
            "error": self.error,
            "captcha_detected": self.captcha_detected,
            "screenshots": self.screenshots,
            "retries_used": self.retries_used,
        }


class WorkflowRunner:
    def __init__(
        self,
        logger: DebugLogger,
        screenshot_mgr: ScreenshotManager,
        network_snap: NetworkSnapshot,
        profile_mgr: ProfileManager,
        headless: bool = False,
    ) -> None:
        self._logger = logger
        self._screenshot_mgr = screenshot_mgr
        self._network_snap = network_snap
        self._profile_mgr = profile_mgr
        self._headless = headless
        self._captcha = CaptchaDetector()

    async def run(
        self,
        workflow: WorkflowConfig,
        profile_id: str,
        credential: Optional[CredentialEntry] = None,
    ) -> WorkflowResult:
        result = WorkflowResult(profile_id)
        result.total_steps = len(workflow.steps)

        fingerprint = self._profile_mgr.get_fingerprint(profile_id)
        if not fingerprint:
            fingerprint = {}

        profile_path = self._profile_mgr.get_profile_path(profile_id)
        context_opts = EnvironmentSimulator.build_context_options(fingerprint)

        self._logger.log("workflow_started", "info", extra={
            "profile_id": profile_id,
            "workflow": workflow.name,
            "target": workflow.target_url,
        })

        playwright = None
        context: Optional[BrowserContext] = None
        try:
            playwright = await async_playwright().start()
            launch_args = EnvironmentSimulator.get_launch_args(fingerprint)

            self._logger.log("browser_launch", "info", extra={"headless": self._headless})

            context = await playwright.chromium.launch_persistent_context(
                profile_path,
                headless=self._headless,
                args=launch_args,
                **context_opts,
            )

            page = await context.new_page()
            self._logger.log("page_open", "success")

            await self._network_snap.capture(
                timezone=fingerprint.get("timezone", ""),
                locale=fingerprint.get("locale", ""),
                user_agent=fingerprint.get("user_agent", ""),
                viewport=tuple(fingerprint.get("viewport", [1920, 1080])),
            )

            for i, step in enumerate(workflow.steps):
                try:
                    await self._execute_step(page, step, credential)
                    result.steps_completed = i + 1
                except Exception as e:
                    error_msg = f"Step {i + 1} ({step.action}): {str(e)}"
                    result.error = error_msg
                    self._logger.log("workflow_failed", "failed", detail=error_msg)

                    if workflow.screenshot_on_failure:
                        ss = await self._screenshot_mgr.capture(
                            page, reason="failure", suffix=f"step{i + 1}"
                        )
                        if ss:
                            result.screenshots.append(ss)
                    break

                captcha_found, captcha_type = await self._captcha.detect(page)
                if captcha_found:
                    result.captcha_detected = True
                    self._logger.log("captcha_detected", "warning", detail=captcha_type)
                    ss = await self._screenshot_mgr.capture(page, reason="captcha")
                    if ss:
                        result.screenshots.append(ss)
                        self._logger.log("captcha_screenshot_saved", "info", detail=ss)
                    self._logger.log("workflow_paused", "warning", detail="CAPTCHA detected")
                    break
            else:
                result.success = True
                self._logger.log("workflow_finished", "success", extra={
                    "profile_id": profile_id,
                    "steps_completed": result.steps_completed,
                })

        except Exception as e:
            result.error = str(e)
            self._logger.log("workflow_failed", "failed", detail=str(e))
        finally:
            if context:
                try:
                    self._logger.log("page_closed", "info")
                    await context.close()
                except Exception:
                    pass
            if playwright:
                try:
                    await playwright.stop()
                except Exception:
                    pass

        return result

    async def _execute_step(
        self,
        page: Page,
        step: WorkflowStep,
        credential: Optional[CredentialEntry] = None,
    ) -> None:
        timeout = step.timeout

        if step.action == "navigate":
            url = step.url or ""
            self._logger.log("navigation_success", "info", detail=url)
            try:
                await page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                self._logger.log("navigation_success", "success", detail=url)
            except Exception:
                self._logger.log("navigation_timeout", "failed", detail=url)
                raise

        elif step.action == "fill":
            selector = step.selector or ""
            value = step.value or ""
            if credential:
                value = value.replace("{{email}}", credential.email)
                value = value.replace("{{password}}", credential.password)
                for k, v in credential.extra_fields.items():
                    value = value.replace(f"{{{{{k}}}}}", str(v))

            self._logger.log("selector_fill_attempt", "info", selector=selector)
            try:
                el = await page.wait_for_selector(selector, timeout=timeout)
                if el:
                    self._logger.log("selector_detected", "success", selector=selector)
                    await el.fill(value)
                    self._logger.log("selector_fill_success", "success", selector=selector)
                else:
                    self._logger.log("selector_missing", "failed", selector=selector)
                    raise RuntimeError(f"Selector not found: {selector}")
            except Exception as e:
                self._logger.log("selector_fill_failed", "failed", selector=selector, detail=str(e))
                raise

        elif step.action == "click":
            selector = step.selector or ""
            self._logger.log("selector_fill_attempt", "info", selector=selector)
            try:
                el = await page.wait_for_selector(selector, timeout=timeout)
                if el:
                    self._logger.log("selector_detected", "success", selector=selector)
                    await el.click()
                else:
                    self._logger.log("selector_missing", "failed", selector=selector)
                    raise RuntimeError(f"Selector not found: {selector}")
            except Exception as e:
                self._logger.log("selector_fill_failed", "failed", selector=selector, detail=str(e))
                raise

        elif step.action == "wait":
            wait_ms = step.timeout
            await asyncio.sleep(wait_ms / 1000)

        elif step.action == "screenshot":
            ss = await self._screenshot_mgr.capture(page, reason="manual")
            if ss:
                self._logger.log("captcha_screenshot_saved", "info", detail=ss)
