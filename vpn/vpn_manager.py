"""
VPN Rotation Scheduler.

Detects installed VPN clients (NordVPN, Surfshark, ExpressVPN) by scanning
Program Files, PATH, and registry entries. Manages connect/disconnect/rotate.
"""

import asyncio
import os
import platform
import shutil
from typing import Any, Dict, List, Optional, Tuple

import aiohttp

from debug.debug_logger import DebugLogger
from utils.helpers import run_subprocess


VPN_CLIENTS = {
    "nordvpn": {
        "exe_names": ["nordvpn.exe", "NordVPN.exe"],
        "cli_name": "nordvpn",
        "connect_cmd": "nordvpn -c -g {location}",
        "disconnect_cmd": "nordvpn -d",
        "program_dirs": [
            r"C:\Program Files\NordVPN",
            r"C:\Program Files (x86)\NordVPN",
        ],
    },
    "surfshark": {
        "exe_names": ["surfshark.exe", "Surfshark.exe"],
        "cli_name": "surfshark",
        "connect_cmd": "surfshark-vpn attack -l {location}",
        "disconnect_cmd": "surfshark-vpn down",
        "program_dirs": [
            r"C:\Program Files\Surfshark",
            r"C:\Program Files (x86)\Surfshark",
        ],
    },
    "expressvpn": {
        "exe_names": ["expressvpn.exe", "ExpressVPN.exe"],
        "cli_name": "expressvpn",
        "connect_cmd": "expressvpn connect {location}",
        "disconnect_cmd": "expressvpn disconnect",
        "program_dirs": [
            r"C:\Program Files\ExpressVPN",
            r"C:\Program Files (x86)\ExpressVPN",
        ],
    },
}


class VPNManager:
    def __init__(self, logger: DebugLogger) -> None:
        self._logger = logger
        self._detected_clients: Dict[str, str] = {}
        self._current_location: Optional[str] = None
        self._current_provider: Optional[str] = None
        self._location_index: int = 0
        self._original_ip: Optional[str] = None

    async def detect_vpn_clients(self) -> Dict[str, str]:
        self._detected_clients = {}
        for name, info in VPN_CLIENTS.items():
            path = self._find_client(name, info)
            if path:
                self._detected_clients[name] = path
                self._logger.log("vpn_detected", "success", detail=f"{name} found at {path}")

        if not self._detected_clients:
            self._logger.log("vpn_detected", "info", detail="No VPN clients found")
        return self._detected_clients

    def _find_client(self, name: str, info: dict) -> Optional[str]:
        for exe_name in info["exe_names"]:
            found = shutil.which(exe_name)
            if found:
                return found

        if platform.system() == "Windows":
            for pdir in info.get("program_dirs", []):
                if os.path.isdir(pdir):
                    for exe_name in info["exe_names"]:
                        full = os.path.join(pdir, exe_name)
                        if os.path.isfile(full):
                            return full

            try:
                import winreg  # type: ignore[import-not-found]
                key_paths = [
                    rf"SOFTWARE\{name}",
                    rf"SOFTWARE\WOW6432Node\{name}",
                ]
                for kp in key_paths:
                    try:
                        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, kp)
                        val, _ = winreg.QueryValueEx(key, "InstallPath")
                        winreg.CloseKey(key)
                        if val and os.path.isdir(val):
                            return val
                    except (FileNotFoundError, OSError):
                        continue
            except ImportError:
                pass

        return None

    async def connect(self, provider: str, location: str, timeout: int = 20) -> bool:
        if provider not in self._detected_clients and provider not in VPN_CLIENTS:
            self._logger.log("vpn_connect_attempt", "failed", detail=f"{provider} not available")
            return False

        self._logger.log("vpn_connect_attempt", "info", detail=f"{provider} -> {location}")

        original_ip = await self._get_public_ip()
        self._original_ip = original_ip

        client_info = VPN_CLIENTS.get(provider, {})
        cmd = client_info.get("connect_cmd", "").format(location=location)
        if not cmd:
            self._logger.log("vpn_connection_failed", "failed", detail="No connect command")
            return False

        returncode, stdout, stderr = await run_subprocess(cmd, timeout=timeout)

        ip_changed = await self._wait_for_ip_change(original_ip, timeout)
        if ip_changed:
            self._current_provider = provider
            self._current_location = location
            new_ip = await self._get_public_ip()
            self._logger.log("vpn_connected", "success", detail=f"{provider}/{location}, IP: {new_ip}")
            self._logger.log("ip_change_detected", "success", extra={"old_ip": original_ip, "new_ip": new_ip})
            return True
        else:
            self._logger.log("vpn_connection_failed", "failed", detail=f"IP unchanged after {timeout}s")
            self._logger.log("ip_change_failed", "failed")
            return False

    async def disconnect(self) -> bool:
        if not self._current_provider:
            return True

        client_info = VPN_CLIENTS.get(self._current_provider, {})
        cmd = client_info.get("disconnect_cmd", "")
        if cmd:
            await run_subprocess(cmd, timeout=15)

        self._logger.log("vpn_disconnect", "success", detail=self._current_provider)
        self._current_provider = None
        self._current_location = None
        return True

    async def rotate(self, provider: str, locations: List[str]) -> bool:
        if not locations:
            return False

        self._location_index = (self._location_index + 1) % len(locations)
        next_location = locations[self._location_index]

        await self.disconnect()
        success = await self.connect(provider, next_location)
        if success:
            self._logger.log("vpn_location_switched", "success", detail=next_location)
        return success

    async def _get_public_ip(self) -> str:
        self._logger.log("ip_check_started", "info")
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    "https://api.ipify.org?format=json",
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    data = await resp.json()
                    ip = data.get("ip", "unknown")
                    self._logger.log("ip_check_success", "success", extra={"ip": ip})
                    return ip
        except Exception:
            return "unknown"

    async def _wait_for_ip_change(self, original_ip: str, timeout: int) -> bool:
        elapsed = 0
        interval = 2
        while elapsed < timeout:
            await asyncio.sleep(interval)
            elapsed += interval
            current_ip = await self._get_public_ip()
            if current_ip != original_ip and current_ip != "unknown":
                return True
        return False

    @property
    def current_location(self) -> Optional[str]:
        return self._current_location

    @property
    def current_provider(self) -> Optional[str]:
        return self._current_provider

    @property
    def detected_clients(self) -> Dict[str, str]:
        return dict(self._detected_clients)
