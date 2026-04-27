"""
Structured Debug Logger — JSON telemetry for all workflow events.

Captures app lifecycle, browser, selector, VPN, network, CAPTCHA, and retry events.
Writes to logs/debug_session.json and emits signals for live UI streaming.
"""

import json
import os
import threading
from typing import Any, Callable, Dict, List, Optional

from config.settings import LOGS_DIR
from utils.helpers import timestamp_now


EVENT_CATEGORIES = {
    "app_lifecycle": [
        "app_start", "config_loaded", "workflow_started",
        "workflow_finished", "workflow_failed",
    ],
    "browser": [
        "browser_launch", "page_open", "navigation_success",
        "navigation_timeout", "page_closed",
    ],
    "selector": [
        "selector_detected", "selector_missing",
        "selector_fill_attempt", "selector_fill_success", "selector_fill_failed",
    ],
    "vpn": [
        "vpn_detected", "vpn_connect_attempt", "vpn_connected",
        "vpn_connection_failed", "vpn_location_switched", "vpn_disconnect",
    ],
    "network": [
        "ip_check_started", "ip_check_success",
        "ip_change_detected", "ip_change_failed",
    ],
    "captcha": [
        "captcha_detected", "captcha_screenshot_saved", "workflow_paused",
    ],
    "retry": [
        "retry_started", "retry_attempt_number",
        "retry_success", "retry_failed",
    ],
}

ALL_EVENTS = []
for events in EVENT_CATEGORIES.values():
    ALL_EVENTS.extend(events)


class DebugLogger:
    def __init__(self, log_dir: Optional[str] = None) -> None:
        self._log_dir = log_dir or LOGS_DIR
        os.makedirs(self._log_dir, exist_ok=True)
        self._log_path = os.path.join(self._log_dir, "debug_session.json")
        self._error_log_path = os.path.join(self._log_dir, "errors.log")
        self._entries: List[Dict[str, Any]] = []
        self._lock = threading.Lock()
        self._listeners: List[Callable[[Dict[str, Any]], None]] = []

    def add_listener(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        self._listeners.append(callback)

    def remove_listener(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        self._listeners = [cb for cb in self._listeners if cb is not callback]

    def log(
        self,
        event: str,
        status: str = "info",
        selector: Optional[str] = None,
        detail: Optional[str] = None,
        extra: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        entry: Dict[str, Any] = {
            "timestamp": timestamp_now(),
            "event": event,
            "status": status,
        }
        if selector:
            entry["selector"] = selector
        if detail:
            entry["detail"] = detail
        if extra:
            entry.update(extra)

        with self._lock:
            self._entries.append(entry)
            self._flush()

        if "fail" in status.lower() or "error" in status.lower():
            self._write_error(entry)

        for cb in self._listeners:
            try:
                cb(entry)
            except Exception:
                pass

        return entry

    def get_entries(self, event_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._lock:
            if event_filter:
                return [e for e in self._entries if e["event"] == event_filter]
            return list(self._entries)

    def get_errors(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [
                e for e in self._entries
                if "fail" in e.get("status", "").lower()
                or "error" in e.get("status", "").lower()
            ]

    def get_summary(self) -> Dict[str, Any]:
        with self._lock:
            total = len(self._entries)
            errors = sum(
                1 for e in self._entries
                if "fail" in e.get("status", "").lower()
                or "error" in e.get("status", "").lower()
            )
            by_category: Dict[str, int] = {}
            for cat, events in EVENT_CATEGORIES.items():
                by_category[cat] = sum(
                    1 for e in self._entries if e["event"] in events
                )
            return {
                "total_events": total,
                "total_errors": errors,
                "by_category": by_category,
            }

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()

    def _flush(self) -> None:
        try:
            with open(self._log_path, "w", encoding="utf-8") as f:
                json.dump(self._entries, f, indent=2, default=str)
        except OSError:
            pass

    def _write_error(self, entry: Dict[str, Any]) -> None:
        try:
            with open(self._error_log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, default=str) + "\n")
        except OSError:
            pass

    @property
    def log_path(self) -> str:
        return self._log_path

    @property
    def error_log_path(self) -> str:
        return self._error_log_path
