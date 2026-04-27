"""
Network Snapshot Debugging — captures public IP, timezone, user agent, locale, viewport.

Stores results in logs/network_snapshot.json for troubleshooting.
"""

import json
import os
from typing import Any, Dict, Optional

import aiohttp

from config.settings import LOGS_DIR
from utils.helpers import timestamp_now


class NetworkSnapshot:
    def __init__(self, log_dir: Optional[str] = None) -> None:
        self._log_dir = log_dir or LOGS_DIR
        os.makedirs(self._log_dir, exist_ok=True)
        self._path = os.path.join(self._log_dir, "network_snapshot.json")
        self._snapshots: list = []

    async def capture(
        self,
        timezone: str = "",
        locale: str = "",
        user_agent: str = "",
        viewport: tuple = (0, 0),
    ) -> Dict[str, Any]:
        ip = await self._get_public_ip()
        snapshot = {
            "timestamp": timestamp_now(),
            "ip": ip,
            "timezone": timezone,
            "locale": locale,
            "user_agent": user_agent,
            "viewport": list(viewport),
        }
        self._snapshots.append(snapshot)
        self._flush()
        return snapshot

    async def _get_public_ip(self) -> str:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    "https://api.ipify.org?format=json", timeout=aiohttp.ClientTimeout(total=10)
                ) as resp:
                    data = await resp.json()
                    return data.get("ip", "unknown")
        except Exception:
            return "unknown"

    def get_latest(self) -> Optional[Dict[str, Any]]:
        if self._snapshots:
            return self._snapshots[-1]
        return None

    def get_all(self) -> list:
        return list(self._snapshots)

    def _flush(self) -> None:
        try:
            with open(self._path, "w", encoding="utf-8") as f:
                json.dump(self._snapshots, f, indent=2, default=str)
        except OSError:
            pass

    @property
    def path(self) -> str:
        return self._path
