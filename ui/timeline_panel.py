"""
Execution Timeline Viewer — vertical timeline log stream.

Shows:
  - VPN connected
  - IP verified
  - browser launched
  - selectors filled
  - form submitted
  - result received

Rendered as a vertical timeline for fast visual debugging.
"""

from typing import Any, Dict, List

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ui.styles import COLORS


TIMELINE_EVENT_MAP = {
    "vpn_connected": ("VPN Connected", COLORS["success"]),
    "vpn_connection_failed": ("VPN Failed", COLORS["error"]),
    "vpn_location_switched": ("VPN Switched", COLORS["warning"]),
    "ip_check_success": ("IP Verified", COLORS["success"]),
    "ip_change_detected": ("IP Changed", COLORS["success"]),
    "ip_change_failed": ("IP Unchanged", COLORS["error"]),
    "browser_launch": ("Browser Launched", COLORS["accent"]),
    "page_open": ("Page Opened", COLORS["text_primary"]),
    "navigation_success": ("Navigated", COLORS["success"]),
    "navigation_timeout": ("Nav Timeout", COLORS["error"]),
    "selector_detected": ("Selector Found", COLORS["success"]),
    "selector_missing": ("Selector Missing", COLORS["error"]),
    "selector_fill_success": ("Field Filled", COLORS["success"]),
    "selector_fill_failed": ("Fill Failed", COLORS["error"]),
    "captcha_detected": ("CAPTCHA Detected", COLORS["warning"]),
    "workflow_started": ("Workflow Started", COLORS["accent"]),
    "workflow_finished": ("Workflow Complete", COLORS["success"]),
    "workflow_failed": ("Workflow Failed", COLORS["error"]),
    "retry_started": ("Retry Started", COLORS["warning"]),
    "retry_success": ("Retry Succeeded", COLORS["success"]),
    "retry_failed": ("Retry Failed", COLORS["error"]),
    "page_closed": ("Page Closed", COLORS["text_secondary"]),
}


class TimelineNode(QWidget):
    def __init__(
        self,
        timestamp: str,
        label: str,
        color: str,
        detail: str = "",
        parent: QWidget = None,
    ) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)

        dot = QLabel("\u25cf")
        dot.setStyleSheet(f"color: {color}; font-size: 18px;")
        dot.setFixedWidth(24)
        dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(dot)

        line_widget = QWidget()
        line_widget.setFixedWidth(2)
        line_widget.setStyleSheet(f"background-color: {COLORS['border']};")
        layout.addWidget(line_widget)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(1)
        text_layout.setContentsMargins(8, 0, 0, 0)

        header = QLabel(f"<b style='color:{color}'>{label}</b>")
        header.setTextFormat(Qt.TextFormat.RichText)
        text_layout.addWidget(header)

        ts_label = QLabel(timestamp)
        ts_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px;")
        text_layout.addWidget(ts_label)

        if detail:
            detail_label = QLabel(detail)
            detail_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px;")
            detail_label.setWordWrap(True)
            text_layout.addWidget(detail_label)

        layout.addLayout(text_layout, stretch=1)


class TimelinePanel(QWidget):
    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self._nodes: List[TimelineNode] = []
        self._build_ui()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)

        title = QLabel("Execution Timeline")
        title.setProperty("class", "heading")
        outer.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._container = QWidget()
        self._timeline_layout = QVBoxLayout(self._container)
        self._timeline_layout.setSpacing(0)
        self._timeline_layout.setContentsMargins(8, 8, 8, 8)
        self._timeline_layout.addStretch()

        scroll.setWidget(self._container)
        outer.addWidget(scroll)

    def add_event(self, entry: Dict[str, Any]) -> None:
        event = entry.get("event", "")
        if event not in TIMELINE_EVENT_MAP:
            return

        label, color = TIMELINE_EVENT_MAP[event]
        ts = entry.get("timestamp", "")
        detail = entry.get("detail", "")
        selector = entry.get("selector", "")
        if selector and not detail:
            detail = selector

        node = TimelineNode(ts, label, color, detail)
        self._nodes.append(node)

        idx = self._timeline_layout.count() - 1
        self._timeline_layout.insertWidget(idx, node)

    def clear(self) -> None:
        for node in self._nodes:
            self._timeline_layout.removeWidget(node)
            node.deleteLater()
        self._nodes.clear()
