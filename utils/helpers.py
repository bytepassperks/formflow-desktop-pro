"""
Shared utility functions used across the application.
"""

import asyncio
import datetime
import json
import os
import platform
from typing import Optional


def timestamp_now() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def timestamp_filename() -> str:
    return datetime.datetime.now().strftime("%Y_%m_%d_%H%M%S")


def is_windows() -> bool:
    return platform.system() == "Windows"


def safe_json_dump(data: dict, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)


def safe_json_load(path: str) -> Optional[dict]:
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


async def run_subprocess(cmd: str, timeout: int = 30) -> tuple:
    try:
        proc = await asyncio.create_subprocess_shell(
            cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(), timeout=timeout
        )
        return proc.returncode, stdout.decode().strip(), stderr.decode().strip()
    except asyncio.TimeoutError:
        proc.kill()
        return -1, "", "Command timed out"
    except Exception as e:
        return -1, "", str(e)
