"""
Application stylesheet and color constants for the desktop UI.
"""

COLORS = {
    "bg_primary": "#1a1a2e",
    "bg_secondary": "#16213e",
    "bg_card": "#0f3460",
    "accent": "#e94560",
    "accent_hover": "#ff6b81",
    "text_primary": "#eaeaea",
    "text_secondary": "#a0a0b0",
    "success": "#2ecc71",
    "warning": "#f39c12",
    "error": "#e74c3c",
    "border": "#2a2a4a",
    "input_bg": "#1e1e3a",
}

STYLESHEET = """
QMainWindow {
    background-color: #1a1a2e;
}
QWidget {
    color: #eaeaea;
    font-family: "Segoe UI", "Consolas", monospace;
    font-size: 13px;
}
QTabWidget::pane {
    border: 1px solid #2a2a4a;
    background-color: #16213e;
    border-radius: 4px;
}
QTabBar::tab {
    background-color: #1a1a2e;
    color: #a0a0b0;
    padding: 8px 16px;
    border: 1px solid #2a2a4a;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background-color: #0f3460;
    color: #eaeaea;
    border-bottom: 2px solid #e94560;
}
QTabBar::tab:hover {
    background-color: #16213e;
}
QPushButton {
    background-color: #e94560;
    color: white;
    border: none;
    padding: 8px 18px;
    border-radius: 4px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #ff6b81;
}
QPushButton:pressed {
    background-color: #c0392b;
}
QPushButton:disabled {
    background-color: #555;
    color: #888;
}
QPushButton[class="secondary"] {
    background-color: #0f3460;
    border: 1px solid #2a2a4a;
}
QPushButton[class="secondary"]:hover {
    background-color: #16213e;
}
QLineEdit, QSpinBox, QComboBox {
    background-color: #1e1e3a;
    border: 1px solid #2a2a4a;
    padding: 6px 10px;
    border-radius: 4px;
    color: #eaeaea;
}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
    border-color: #e94560;
}
QTextEdit, QPlainTextEdit {
    background-color: #1e1e3a;
    border: 1px solid #2a2a4a;
    border-radius: 4px;
    color: #eaeaea;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 12px;
}
QGroupBox {
    border: 1px solid #2a2a4a;
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 16px;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #e94560;
}
QCheckBox {
    spacing: 6px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #2a2a4a;
    border-radius: 3px;
    background-color: #1e1e3a;
}
QCheckBox::indicator:checked {
    background-color: #e94560;
    border-color: #e94560;
}
QScrollBar:vertical {
    background-color: #1a1a2e;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background-color: #2a2a4a;
    border-radius: 5px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover {
    background-color: #e94560;
}
QLabel[class="heading"] {
    font-size: 16px;
    font-weight: bold;
    color: #e94560;
}
QLabel[class="status-success"] {
    color: #2ecc71;
    font-weight: bold;
}
QLabel[class="status-error"] {
    color: #e74c3c;
    font-weight: bold;
}
QLabel[class="status-warning"] {
    color: #f39c12;
    font-weight: bold;
}
QProgressBar {
    border: 1px solid #2a2a4a;
    border-radius: 4px;
    text-align: center;
    background-color: #1e1e3a;
    color: #eaeaea;
}
QProgressBar::chunk {
    background-color: #e94560;
    border-radius: 3px;
}
QTableWidget {
    background-color: #1e1e3a;
    border: 1px solid #2a2a4a;
    gridline-color: #2a2a4a;
    border-radius: 4px;
}
QTableWidget::item {
    padding: 4px;
}
QHeaderView::section {
    background-color: #0f3460;
    color: #eaeaea;
    padding: 6px;
    border: 1px solid #2a2a4a;
    font-weight: bold;
}
QStatusBar {
    background-color: #0f3460;
    color: #a0a0b0;
    border-top: 1px solid #2a2a4a;
}
"""
