"""
Browser Environment Simulation Layer.

Each workflow profile optionally randomizes timezone, locale, viewport,
user agent, color scheme, and language header from the fingerprint seed.
"""

from typing import Any, Dict, Optional


class EnvironmentSimulator:
    @staticmethod
    def build_context_options(fingerprint: Dict[str, Any]) -> Dict[str, Any]:
        opts: Dict[str, Any] = {}

        viewport = fingerprint.get("viewport", [1920, 1080])
        if isinstance(viewport, (list, tuple)) and len(viewport) == 2:
            opts["viewport"] = {"width": viewport[0], "height": viewport[1]}

        locale = fingerprint.get("locale")
        if locale:
            opts["locale"] = locale

        tz = fingerprint.get("timezone")
        if tz:
            opts["timezone_id"] = tz

        ua = fingerprint.get("user_agent")
        if ua:
            opts["user_agent"] = ua

        color = fingerprint.get("color_scheme")
        if color and color in ("light", "dark", "no-preference"):
            opts["color_scheme"] = color

        lang = fingerprint.get("language")
        if lang:
            opts["extra_http_headers"] = {"Accept-Language": lang}

        return opts

    @staticmethod
    def get_launch_args(fingerprint: Dict[str, Any]) -> list:
        args = ["--disable-blink-features=AutomationControlled"]
        tz = fingerprint.get("timezone")
        if tz:
            args.append(f"--timezone={tz}")
        lang = fingerprint.get("language")
        if lang:
            args.append(f"--lang={lang}")
        return args
