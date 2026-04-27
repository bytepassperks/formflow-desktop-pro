"""
Main Application Window — tabbed interface with Config, Debug, Timeline, and Results.

Orchestrates workflow execution, VPN management, and live event streaming.
"""

import asyncio
import sys
import threading
from typing import Optional

from PySide6.QtCore import QTimer, Signal, Slot, Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QStatusBar,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from automation.profile_manager import ProfileManager
from automation.workflow_runner import WorkflowResult
from automation.workflow_scheduler import WorkflowScheduler
from config.settings import SessionConfig, ensure_directories
from debug.bundle_exporter import BundleExporter
from debug.debug_logger import DebugLogger
from debug.network_snapshot import NetworkSnapshot
from debug.screenshot_manager import ScreenshotManager
from ui.config_panel import ConfigPanel
from ui.debug_panel import DebugPanel
from ui.results_panel import ResultsPanel
from ui.styles import STYLESHEET
from ui.timeline_panel import TimelinePanel
from vpn.vpn_manager import VPNManager


class MainWindow(QMainWindow):
    _workflow_done = Signal(list)
    _progress_update = Signal(object)

    def __init__(self) -> None:
        super().__init__()
        ensure_directories()

        self._logger = DebugLogger()
        self._screenshot_mgr = ScreenshotManager()
        self._network_snap = NetworkSnapshot()
        self._profile_mgr = ProfileManager()
        self._bundle_exporter = BundleExporter()
        self._vpn_manager = VPNManager(self._logger)
        self._scheduler: Optional[WorkflowScheduler] = None
        self._run_thread: Optional[threading.Thread] = None

        self._logger.log("app_start", "success")
        self._init_ui()
        self._connect_signals()

    def _init_ui(self) -> None:
        self.setWindowTitle("FormFlow Desktop Pro")
        self.setMinimumSize(1100, 750)
        self.setStyleSheet(STYLESHEET)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(10, 10, 10, 10)

        # Header
        header = QHBoxLayout()
        title = QLabel("FormFlow Desktop Pro")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #e94560;")
        header.addWidget(title)

        subtitle = QLabel("Network & Environment-Aware Workflow Testing Studio")
        subtitle.setStyleSheet("color: #a0a0b0; font-size: 12px;")
        header.addWidget(subtitle)
        header.addStretch()

        self._run_btn = QPushButton("Run Workflows")
        self._run_btn.setFixedWidth(160)
        self._run_btn.clicked.connect(self._on_run)
        header.addWidget(self._run_btn)

        self._stop_btn = QPushButton("Stop")
        self._stop_btn.setProperty("class", "secondary")
        self._stop_btn.setFixedWidth(80)
        self._stop_btn.setEnabled(False)
        self._stop_btn.clicked.connect(self._on_stop)
        header.addWidget(self._stop_btn)

        main_layout.addLayout(header)

        # Progress
        self._progress = QProgressBar()
        self._progress.setVisible(False)
        main_layout.addWidget(self._progress)

        # Tab widget
        self._tabs = QTabWidget()

        self._config_panel = ConfigPanel()
        self._tabs.addTab(self._config_panel, "Configuration")

        self._debug_panel = DebugPanel(self._logger, self._bundle_exporter)
        self._tabs.addTab(self._debug_panel, "Debug Console")

        self._timeline_panel = TimelinePanel()
        self._tabs.addTab(self._timeline_panel, "Timeline")

        self._results_panel = ResultsPanel()
        self._tabs.addTab(self._results_panel, "Results")

        main_layout.addWidget(self._tabs)

        # Status bar
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        self._status_bar.showMessage("Ready")

    def _connect_signals(self) -> None:
        self._workflow_done.connect(self._on_workflow_done)
        self._progress_update.connect(self._on_progress)
        self._logger.add_listener(self._timeline_panel.add_event)

    @Slot()
    def _on_run(self) -> None:
        config = self._config_panel.get_config()
        config.save()
        self._logger.log("config_loaded", "success")

        self._logger.clear()
        self._timeline_panel.clear()
        self._results_panel.clear()

        self._run_btn.setEnabled(False)
        self._stop_btn.setEnabled(True)
        self._progress.setVisible(True)
        total = len(config.credentials) if config.credentials else 1
        self._progress.setMaximum(total)
        self._progress.setValue(0)

        self._status_bar.showMessage("Running workflows...")
        self._tabs.setCurrentWidget(self._debug_panel)

        self._run_thread = threading.Thread(
            target=self._run_async, args=(config,), daemon=True
        )
        self._run_thread.start()

    def _run_async(self, config: SessionConfig) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            results = loop.run_until_complete(self._execute(config))
            self._workflow_done.emit(results)
        except Exception as e:
            self._logger.log("workflow_failed", "failed", detail=str(e))
            self._workflow_done.emit([])
        finally:
            loop.close()

    async def _execute(self, config: SessionConfig) -> list:
        if config.vpn.enabled:
            await self._vpn_manager.detect_vpn_clients()

        self._scheduler = WorkflowScheduler(
            config=config,
            logger=self._logger,
            screenshot_mgr=self._screenshot_mgr,
            network_snap=self._network_snap,
            profile_mgr=self._profile_mgr,
            vpn_manager=self._vpn_manager if config.vpn.enabled else None,
        )
        self._scheduler.set_progress_callback(
            lambda r: self._progress_update.emit(r)
        )

        results = await self._scheduler.execute_all()

        if config.vpn.enabled:
            await self._vpn_manager.disconnect()

        return results

    @Slot(list)
    def _on_workflow_done(self, results: list) -> None:
        self._run_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)
        self._progress.setVisible(False)

        result_objects = [r for r in results if isinstance(r, WorkflowResult)]
        self._results_panel.update_results(result_objects)
        self._tabs.setCurrentWidget(self._results_panel)

        success = sum(1 for r in result_objects if r.success)
        total = len(result_objects)
        self._status_bar.showMessage(f"Done: {success}/{total} succeeded")

    @Slot(object)
    def _on_progress(self, result: object) -> None:
        current = self._progress.value() + 1
        self._progress.setValue(current)

    @Slot()
    def _on_stop(self) -> None:
        if self._scheduler:
            self._scheduler.cancel()
        self._stop_btn.setEnabled(False)
        self._status_bar.showMessage("Stopping...")
