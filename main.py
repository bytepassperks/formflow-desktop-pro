"""
FormFlow Desktop Pro — Main Entry Point.

Network & Environment-Aware Registration Workflow Testing Studio.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from config.settings import ensure_directories
from ui.main_window import MainWindow


def main() -> None:
    ensure_directories()

    app = QApplication(sys.argv)
    app.setApplicationName("FormFlow Desktop Pro")
    app.setOrganizationName("FormFlow")

    font = QFont("Segoe UI", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
