"""
Application-wide settings and default configuration values.
"""

import json
import os
from dataclasses import dataclass, field, asdict
from typing import List, Optional


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILES_DIR = os.path.join(BASE_DIR, "profiles")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
SCREENSHOTS_DIR = os.path.join(LOGS_DIR, "screenshots")
BUNDLES_DIR = os.path.join(BASE_DIR, "bundles")
CONFIG_DIR = os.path.join(BASE_DIR, "config")
SESSION_CONFIG_PATH = os.path.join(CONFIG_DIR, "session_config.json")

DEFAULT_TIMEZONES = [
    "America/New_York",
    "America/Chicago",
    "America/Los_Angeles",
    "Europe/London",
    "Europe/Berlin",
    "Europe/Paris",
    "Asia/Kolkata",
    "Asia/Tokyo",
    "Asia/Shanghai",
    "Australia/Sydney",
]

DEFAULT_LOCALES = [
    "en-US", "en-GB", "de-DE", "fr-FR", "es-ES",
    "it-IT", "pt-BR", "ja-JP", "zh-CN", "hi-IN",
]

DEFAULT_VIEWPORTS = [
    (1920, 1080),
    (1366, 768),
    (1440, 900),
    (1536, 864),
    (1280, 720),
    (1600, 900),
]

DEFAULT_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_2) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

COLOR_SCHEMES = ["light", "dark", "no-preference"]


@dataclass
class WorkflowStep:
    action: str  # "navigate", "fill", "click", "wait", "screenshot"
    selector: Optional[str] = None
    value: Optional[str] = None
    url: Optional[str] = None
    timeout: int = 10000


@dataclass
class WorkflowConfig:
    name: str = "default_workflow"
    target_url: str = ""
    steps: List[WorkflowStep] = field(default_factory=list)
    max_retries: int = 2
    timeout_per_step: int = 10000
    screenshot_on_failure: bool = True


@dataclass
class CredentialEntry:
    email: str = ""
    password: str = ""
    extra_fields: dict = field(default_factory=dict)


@dataclass
class VPNConfig:
    enabled: bool = False
    provider: str = ""  # "nordvpn", "surfshark", "expressvpn"
    locations: List[str] = field(default_factory=list)
    rotation_strategy: str = "round-robin"
    connection_timeout: int = 20


@dataclass
class SessionConfig:
    max_parallel_runs: int = 3
    workflow: WorkflowConfig = field(default_factory=WorkflowConfig)
    credentials: List[CredentialEntry] = field(default_factory=list)
    vpn: VPNConfig = field(default_factory=VPNConfig)
    randomize_environment: bool = True
    headless: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    def save(self, path: Optional[str] = None) -> None:
        path = path or SESSION_CONFIG_PATH
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: Optional[str] = None) -> "SessionConfig":
        path = path or SESSION_CONFIG_PATH
        if not os.path.exists(path):
            return cls()
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        cfg = cls()
        cfg.max_parallel_runs = data.get("max_parallel_runs", 3)
        cfg.randomize_environment = data.get("randomize_environment", True)
        cfg.headless = data.get("headless", False)

        wf = data.get("workflow", {})
        cfg.workflow = WorkflowConfig(
            name=wf.get("name", "default_workflow"),
            target_url=wf.get("target_url", ""),
            steps=[WorkflowStep(**s) for s in wf.get("steps", [])],
            max_retries=wf.get("max_retries", 2),
            timeout_per_step=wf.get("timeout_per_step", 10000),
            screenshot_on_failure=wf.get("screenshot_on_failure", True),
        )
        cfg.credentials = [
            CredentialEntry(**c) for c in data.get("credentials", [])
        ]
        vpn_data = data.get("vpn", {})
        cfg.vpn = VPNConfig(
            enabled=vpn_data.get("enabled", False),
            provider=vpn_data.get("provider", ""),
            locations=vpn_data.get("locations", []),
            rotation_strategy=vpn_data.get("rotation_strategy", "round-robin"),
            connection_timeout=vpn_data.get("connection_timeout", 20),
        )
        return cfg


def ensure_directories() -> None:
    for d in [PROFILES_DIR, LOGS_DIR, SCREENSHOTS_DIR, BUNDLES_DIR, CONFIG_DIR]:
        os.makedirs(d, exist_ok=True)
