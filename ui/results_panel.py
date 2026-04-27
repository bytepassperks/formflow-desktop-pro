"""
Results Panel — shows summary table of workflow execution results.
"""

from typing import Any, Dict, List

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from automation.workflow_runner import WorkflowResult
from ui.styles import COLORS


class ResultsPanel(QWidget):
    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # Summary cards
        summary_group = QGroupBox("Summary")
        summary_layout = QHBoxLayout(summary_group)

        self._total_label = QLabel("Total: 0")
        self._total_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['text_primary']};")
        summary_layout.addWidget(self._total_label)

        self._success_label = QLabel("Success: 0")
        self._success_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['success']};")
        summary_layout.addWidget(self._success_label)

        self._failed_label = QLabel("Failed: 0")
        self._failed_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['error']};")
        summary_layout.addWidget(self._failed_label)

        self._captcha_label = QLabel("CAPTCHA: 0")
        self._captcha_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['warning']};")
        summary_layout.addWidget(self._captcha_label)

        layout.addWidget(summary_group)

        # Results table
        self._table = QTableWidget()
        self._table.setColumnCount(6)
        self._table.setHorizontalHeaderLabels([
            "Profile", "Status", "Steps", "Retries", "Error", "Screenshots",
        ])
        header = self._table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self._table)

    def update_results(self, results: List[WorkflowResult]) -> None:
        total = len(results)
        success = sum(1 for r in results if r.success)
        failed = sum(1 for r in results if not r.success and not r.captcha_detected)
        captcha = sum(1 for r in results if r.captcha_detected)

        self._total_label.setText(f"Total: {total}")
        self._success_label.setText(f"Success: {success}")
        self._failed_label.setText(f"Failed: {failed}")
        self._captcha_label.setText(f"CAPTCHA: {captcha}")

        self._table.setRowCount(total)
        for i, r in enumerate(results):
            self._table.setItem(i, 0, QTableWidgetItem(r.profile_id))

            status_text = "Success" if r.success else ("CAPTCHA" if r.captcha_detected else "Failed")
            status_item = QTableWidgetItem(status_text)
            if r.success:
                status_item.setForeground(Qt.GlobalColor.green)
            elif r.captcha_detected:
                status_item.setForeground(Qt.GlobalColor.yellow)
            else:
                status_item.setForeground(Qt.GlobalColor.red)
            self._table.setItem(i, 1, status_item)

            self._table.setItem(i, 2, QTableWidgetItem(
                f"{r.steps_completed}/{r.total_steps}"
            ))
            self._table.setItem(i, 3, QTableWidgetItem(str(r.retries_used)))
            self._table.setItem(i, 4, QTableWidgetItem(r.error or ""))
            self._table.setItem(i, 5, QTableWidgetItem(str(len(r.screenshots))))

    def clear(self) -> None:
        self._table.setRowCount(0)
        self._total_label.setText("Total: 0")
        self._success_label.setText("Success: 0")
        self._failed_label.setText("Failed: 0")
        self._captcha_label.setText("CAPTCHA: 0")
