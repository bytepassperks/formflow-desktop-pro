"""
Screenshot Debug Capture Engine — automatic screenshot capture on failures.

Captures screenshots on workflow failure, selector missing, captcha detected,
and timeout events. Saves to logs/screenshots/.
"""

import os
from typing import Optional

from config.settings import SCREENSHOTS_DIR
from utils.helpers import timestamp_filename


class ScreenshotManager:
    def __init__(self, screenshot_dir: Optional[str] = None) -> None:
        self._dir = screenshot_dir or SCREENSHOTS_DIR
        os.makedirs(self._dir, exist_ok=True)

    async def capture(
        self,
        page: object,
        reason: str = "failure",
        suffix: str = "",
    ) -> Optional[str]:
        filename = f"{reason}_{timestamp_filename()}"
        if suffix:
            filename += f"_{suffix}"
        filename += ".png"
        path = os.path.join(self._dir, filename)
        try:
            await page.screenshot(path=path, full_page=True)  # type: ignore[attr-defined]
            return path
        except Exception:
            return None

    def get_all_screenshots(self) -> list:
        if not os.path.exists(self._dir):
            return []
        files = [
            os.path.join(self._dir, f)
            for f in sorted(os.listdir(self._dir))
            if f.endswith(".png")
        ]
        return files

    @property
    def directory(self) -> str:
        return self._dir
