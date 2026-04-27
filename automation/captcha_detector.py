"""
CAPTCHA Detection Monitor.

Detects the presence of reCAPTCHA, hCaptcha, and common captcha patterns.
When detected: pauses workflow, captures screenshot, logs event, notifies UI.
Does NOT bypass CAPTCHA.
"""

from typing import Optional, Tuple


RECAPTCHA_SELECTORS = [
    'iframe[src*="recaptcha"]',
    'iframe[src*="google.com/recaptcha"]',
    ".g-recaptcha",
    "#recaptcha",
]

HCAPTCHA_SELECTORS = [
    'iframe[src*="hcaptcha"]',
    ".h-captcha",
    "#hcaptcha",
]

GENERIC_CAPTCHA_SELECTORS = [
    '[class*="captcha"]',
    '[id*="captcha"]',
    '[class*="CAPTCHA"]',
    '[id*="CAPTCHA"]',
    'img[src*="captcha"]',
]


class CaptchaDetector:
    @staticmethod
    async def detect(page: object) -> Tuple[bool, Optional[str]]:
        for sel in RECAPTCHA_SELECTORS:
            try:
                elem = await page.query_selector(sel)  # type: ignore[attr-defined]
                if elem:
                    return True, "recaptcha"
            except Exception:
                continue

        for sel in HCAPTCHA_SELECTORS:
            try:
                elem = await page.query_selector(sel)  # type: ignore[attr-defined]
                if elem:
                    return True, "hcaptcha"
            except Exception:
                continue

        for sel in GENERIC_CAPTCHA_SELECTORS:
            try:
                elem = await page.query_selector(sel)  # type: ignore[attr-defined]
                if elem:
                    return True, "generic_captcha"
            except Exception:
                continue

        return False, None
