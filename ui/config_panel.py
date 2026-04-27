"""
Configuration Panel — workflow setup, credentials, VPN, and execution settings.
"""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from config.settings import SessionConfig, VPNConfig, WorkflowConfig, WorkflowStep, CredentialEntry


class ConfigPanel(QWidget):
    config_changed = Signal(object)

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # --- Workflow Settings ---
        wf_group = QGroupBox("Workflow Settings")
        wf_layout = QVBoxLayout(wf_group)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Workflow Name:"))
        self._wf_name = QLineEdit("default_workflow")
        row1.addWidget(self._wf_name)
        wf_layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Target URL:"))
        self._target_url = QLineEdit()
        self._target_url.setPlaceholderText("https://example.com/register")
        row2.addWidget(self._target_url)
        wf_layout.addLayout(row2)

        wf_layout.addWidget(QLabel("Workflow Steps (JSON):"))
        self._steps_editor = QPlainTextEdit()
        self._steps_editor.setPlaceholderText(
            '[\n'
            '  {"action": "navigate", "url": "https://example.com/register"},\n'
            '  {"action": "fill", "selector": "#email", "value": "{{email}}"},\n'
            '  {"action": "fill", "selector": "#password", "value": "{{password}}"},\n'
            '  {"action": "click", "selector": "#submit"}\n'
            ']'
        )
        self._steps_editor.setMinimumHeight(120)
        wf_layout.addWidget(self._steps_editor)

        row3 = QHBoxLayout()
        row3.addWidget(QLabel("Max Retries:"))
        self._max_retries = QSpinBox()
        self._max_retries.setRange(0, 10)
        self._max_retries.setValue(2)
        row3.addWidget(self._max_retries)
        row3.addWidget(QLabel("Timeout (ms):"))
        self._timeout = QSpinBox()
        self._timeout.setRange(1000, 120000)
        self._timeout.setValue(10000)
        self._timeout.setSingleStep(1000)
        row3.addWidget(self._timeout)
        wf_layout.addLayout(row3)

        self._screenshot_on_fail = QCheckBox("Screenshot on failure")
        self._screenshot_on_fail.setChecked(True)
        wf_layout.addWidget(self._screenshot_on_fail)

        layout.addWidget(wf_group)

        # --- Credentials ---
        cred_group = QGroupBox("Credentials")
        cred_layout = QVBoxLayout(cred_group)

        cred_layout.addWidget(QLabel("Credentials (one per line: email,password):"))
        self._creds_editor = QPlainTextEdit()
        self._creds_editor.setPlaceholderText(
            "user1@test.com,Password123\nuser2@test.com,Password456"
        )
        self._creds_editor.setMaximumHeight(80)
        cred_layout.addWidget(self._creds_editor)

        layout.addWidget(cred_group)

        # --- Execution Settings ---
        exec_group = QGroupBox("Execution Settings")
        exec_layout = QVBoxLayout(exec_group)

        row4 = QHBoxLayout()
        row4.addWidget(QLabel("Parallel Runs (1-5):"))
        self._parallel = QSpinBox()
        self._parallel.setRange(1, 5)
        self._parallel.setValue(3)
        row4.addWidget(self._parallel)
        exec_layout.addLayout(row4)

        self._randomize_env = QCheckBox("Randomize browser environment")
        self._randomize_env.setChecked(True)
        exec_layout.addWidget(self._randomize_env)

        self._headless = QCheckBox("Headless mode")
        exec_layout.addWidget(self._headless)

        layout.addWidget(exec_group)

        # --- VPN Settings ---
        vpn_group = QGroupBox("VPN Settings")
        vpn_layout = QVBoxLayout(vpn_group)

        self._vpn_enabled = QCheckBox("Enable VPN rotation")
        vpn_layout.addWidget(self._vpn_enabled)

        row5 = QHBoxLayout()
        row5.addWidget(QLabel("Provider:"))
        self._vpn_provider = QComboBox()
        self._vpn_provider.addItems(["nordvpn", "surfshark", "expressvpn"])
        row5.addWidget(self._vpn_provider)
        vpn_layout.addLayout(row5)

        vpn_layout.addWidget(QLabel("Locations (comma-separated):"))
        self._vpn_locations = QLineEdit()
        self._vpn_locations.setPlaceholderText("United States, Germany, Japan")
        vpn_layout.addWidget(self._vpn_locations)

        row6 = QHBoxLayout()
        row6.addWidget(QLabel("Connection Timeout (s):"))
        self._vpn_timeout = QSpinBox()
        self._vpn_timeout.setRange(5, 60)
        self._vpn_timeout.setValue(20)
        row6.addWidget(self._vpn_timeout)
        vpn_layout.addLayout(row6)

        layout.addWidget(vpn_group)

        # --- Buttons ---
        btn_row = QHBoxLayout()
        self._save_btn = QPushButton("Save Config")
        self._save_btn.clicked.connect(self._on_save)
        btn_row.addWidget(self._save_btn)

        self._load_btn = QPushButton("Load Config")
        self._load_btn.setProperty("class", "secondary")
        self._load_btn.clicked.connect(self._on_load)
        btn_row.addWidget(self._load_btn)
        layout.addLayout(btn_row)

        layout.addStretch()

    def get_config(self) -> SessionConfig:
        import json

        steps = []
        try:
            raw = json.loads(self._steps_editor.toPlainText())
            steps = [WorkflowStep(**s) for s in raw]
        except Exception:
            pass

        creds = []
        for line in self._creds_editor.toPlainText().strip().splitlines():
            parts = line.strip().split(",", 1)
            if len(parts) == 2:
                creds.append(CredentialEntry(email=parts[0].strip(), password=parts[1].strip()))

        locations = [
            loc.strip()
            for loc in self._vpn_locations.text().split(",")
            if loc.strip()
        ]

        return SessionConfig(
            max_parallel_runs=self._parallel.value(),
            workflow=WorkflowConfig(
                name=self._wf_name.text(),
                target_url=self._target_url.text(),
                steps=steps,
                max_retries=self._max_retries.value(),
                timeout_per_step=self._timeout.value(),
                screenshot_on_failure=self._screenshot_on_fail.isChecked(),
            ),
            credentials=creds,
            vpn=VPNConfig(
                enabled=self._vpn_enabled.isChecked(),
                provider=self._vpn_provider.currentText(),
                locations=locations,
                connection_timeout=self._vpn_timeout.value(),
            ),
            randomize_environment=self._randomize_env.isChecked(),
            headless=self._headless.isChecked(),
        )

    def load_config(self, config: SessionConfig) -> None:
        import json

        self._wf_name.setText(config.workflow.name)
        self._target_url.setText(config.workflow.target_url)
        self._max_retries.setValue(config.workflow.max_retries)
        self._timeout.setValue(config.workflow.timeout_per_step)
        self._screenshot_on_fail.setChecked(config.workflow.screenshot_on_failure)

        steps_data = [
            {k: v for k, v in s.__dict__.items() if v is not None}
            for s in config.workflow.steps
        ]
        self._steps_editor.setPlainText(json.dumps(steps_data, indent=2))

        cred_lines = [f"{c.email},{c.password}" for c in config.credentials]
        self._creds_editor.setPlainText("\n".join(cred_lines))

        self._parallel.setValue(config.max_parallel_runs)
        self._randomize_env.setChecked(config.randomize_environment)
        self._headless.setChecked(config.headless)

        self._vpn_enabled.setChecked(config.vpn.enabled)
        idx = self._vpn_provider.findText(config.vpn.provider)
        if idx >= 0:
            self._vpn_provider.setCurrentIndex(idx)
        self._vpn_locations.setText(", ".join(config.vpn.locations))
        self._vpn_timeout.setValue(config.vpn.connection_timeout)

    def _on_save(self) -> None:
        config = self.get_config()
        config.save()
        self.config_changed.emit(config)

    def _on_load(self) -> None:
        config = SessionConfig.load()
        self.load_config(config)
