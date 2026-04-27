"""
Debug Console Panel — live event stream, selector activity, VPN status,
retry counter, IP detection status. Export and troubleshooting buttons.
"""

import json
import os
import subprocess
import sys
from typing import Any, Dict, Optional

from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from debug.bundle_exporter import BundleExporter
from debug.debug_logger import DebugLogger
from config.settings import SCREENSHOTS_DIR
from ui.styles import COLORS


class DebugPanel(QWidget):
    bundle_exported = Signal(str)

    def __init__(
        self,
        logger: DebugLogger,
        bundle_exporter: BundleExporter,
        parent: QWidget = None,
    ) -> None:
        super().__init__(parent)
        self._logger = logger
        self._bundle_exporter = bundle_exporter
        self._logger.add_listener(self._on_event)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # --- Status Row ---
        status_group = QGroupBox("Live Status")
        status_layout = QHBoxLayout(status_group)

        self._vpn_label = QLabel("VPN: ---")
        status_layout.addWidget(self._vpn_label)

        self._ip_label = QLabel("IP: ---")
        status_layout.addWidget(self._ip_label)

        self._retry_label = QLabel("Retries: 0")
        status_layout.addWidget(self._retry_label)

        self._selector_label = QLabel("Selector: ---")
        status_layout.addWidget(self._selector_label)

        layout.addWidget(status_group)

        # --- Event Stream ---
        stream_group = QGroupBox("Event Stream")
        stream_layout = QVBoxLayout(stream_group)
        self._event_log = QPlainTextEdit()
        self._event_log.setReadOnly(True)
        self._event_log.setMaximumBlockCount(5000)
        stream_layout.addWidget(self._event_log)
        layout.addWidget(stream_group)

        # --- Buttons ---
        btn_layout = QHBoxLayout()

        self._export_btn = QPushButton("Export Debug Logs")
        self._export_btn.clicked.connect(self._export_logs)
        btn_layout.addWidget(self._export_btn)

        self._screenshots_btn = QPushButton("Open Screenshots")
        self._screenshots_btn.clicked.connect(self._open_screenshots)
        btn_layout.addWidget(self._screenshots_btn)

        self._copy_errors_btn = QPushButton("Copy Error Summary")
        self._copy_errors_btn.clicked.connect(self._copy_errors)
        btn_layout.addWidget(self._copy_errors_btn)

        self._bundle_btn = QPushButton("Generate Bundle")
        self._bundle_btn.clicked.connect(self._generate_bundle)
        btn_layout.addWidget(self._bundle_btn)

        self._clear_btn = QPushButton("Clear")
        self._clear_btn.setProperty("class", "secondary")
        self._clear_btn.clicked.connect(self._clear_log)
        btn_layout.addWidget(self._clear_btn)

        layout.addLayout(btn_layout)

    def _on_event(self, entry: Dict[str, Any]) -> None:
        event = entry.get("event", "")
        status = entry.get("status", "")
        ts = entry.get("timestamp", "")
        selector = entry.get("selector", "")
        detail = entry.get("detail", "")

        color = COLORS["text_primary"]
        if "fail" in status.lower() or "error" in status.lower():
            color = COLORS["error"]
        elif status == "success":
            color = COLORS["success"]
        elif status == "warning":
            color = COLORS["warning"]

        parts = [f"[{ts}]", event]
        if selector:
            parts.append(f"sel={selector}")
        if detail:
            parts.append(detail)
        if status:
            parts.append(f"({status})")
        line = " | ".join(parts)

        self._event_log.appendHtml(f'<span style="color:{color}">{line}</span>')

        if "vpn" in event:
            self._vpn_label.setText(f"VPN: {detail or status}")
        if "ip_check" in event:
            ip = entry.get("ip", entry.get("extra", {}).get("ip", ""))
            if ip:
                self._ip_label.setText(f"IP: {ip}")
        if "retry" in event:
            attempt = entry.get("extra", {}).get("attempt", "")
            if attempt:
                self._retry_label.setText(f"Retries: {attempt}")
        if "selector" in event and selector:
            self._selector_label.setText(f"Selector: {selector}")

    def update_vpn_status(self, text: str) -> None:
        self._vpn_label.setText(f"VPN: {text}")

    def update_ip_status(self, ip: str) -> None:
        self._ip_label.setText(f"IP: {ip}")

    def _export_logs(self) -> None:
        path = self._logger.log_path
        if os.path.exists(path):
            if sys.platform == "win32":
                os.startfile(path)  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["xdg-open", path])

    def _open_screenshots(self) -> None:
        os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(SCREENSHOTS_DIR)  # type: ignore[attr-defined]
        else:
            subprocess.Popen(["xdg-open", SCREENSHOTS_DIR])

    def _copy_errors(self) -> None:
        errors = self._logger.get_errors()
        summary = json.dumps(errors, indent=2, default=str)
        from PySide6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        if clipboard:
            clipboard.setText(summary)

    def _generate_bundle(self) -> None:
        path = self._bundle_exporter.export()
        self.bundle_exported.emit(path)
        self._event_log.appendHtml(
            f'<span style="color:{COLORS["success"]}">Bundle exported: {path}</span>'
        )

    def _clear_log(self) -> None:
        self._event_log.clear()
