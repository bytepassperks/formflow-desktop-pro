"""
Multi-Profile Browser Isolation Engine.

Each workflow execution runs inside an isolated Playwright browser profile
with its own cookies, localStorage, sessionStorage, cache, and fingerprint seed.
"""

import json
import os
import shutil
from typing import Any, Dict, List, Optional

from config.settings import (
    COLOR_SCHEMES,
    DEFAULT_LOCALES,
    DEFAULT_TIMEZONES,
    DEFAULT_USER_AGENTS,
    DEFAULT_VIEWPORTS,
    PROFILES_DIR,
)

import random


class ProfileManager:
    def __init__(self, profiles_dir: Optional[str] = None) -> None:
        self._dir = profiles_dir or PROFILES_DIR
        os.makedirs(self._dir, exist_ok=True)

    def create_profile(self, profile_id: str, fingerprint: Optional[Dict[str, Any]] = None) -> str:
        profile_path = os.path.join(self._dir, profile_id)
        os.makedirs(profile_path, exist_ok=True)

        seed = fingerprint or self._generate_random_fingerprint()
        seed_path = os.path.join(profile_path, "fingerprint_seed.json")
        with open(seed_path, "w", encoding="utf-8") as f:
            json.dump(seed, f, indent=2)

        return profile_path

    def get_profile_path(self, profile_id: str) -> str:
        return os.path.join(self._dir, profile_id)

    def get_fingerprint(self, profile_id: str) -> Optional[Dict[str, Any]]:
        seed_path = os.path.join(self._dir, profile_id, "fingerprint_seed.json")
        if not os.path.exists(seed_path):
            return None
        with open(seed_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def list_profiles(self) -> List[str]:
        if not os.path.exists(self._dir):
            return []
        return sorted(
            d for d in os.listdir(self._dir)
            if os.path.isdir(os.path.join(self._dir, d))
        )

    def delete_profile(self, profile_id: str) -> bool:
        path = os.path.join(self._dir, profile_id)
        if os.path.exists(path):
            shutil.rmtree(path)
            return True
        return False

    def ensure_profiles(self, count: int) -> List[str]:
        existing = self.list_profiles()
        while len(existing) < count:
            idx = len(existing) + 1
            pid = f"profile_{idx:03d}"
            self.create_profile(pid)
            existing.append(pid)
        return existing[:count]

    def _generate_random_fingerprint(self) -> Dict[str, Any]:
        viewport = random.choice(DEFAULT_VIEWPORTS)
        return {
            "timezone": random.choice(DEFAULT_TIMEZONES),
            "locale": random.choice(DEFAULT_LOCALES),
            "viewport": list(viewport),
            "user_agent": random.choice(DEFAULT_USER_AGENTS),
            "color_scheme": random.choice(COLOR_SCHEMES),
            "language": random.choice(DEFAULT_LOCALES).split("-")[0],
        }
