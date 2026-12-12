"""Entry point for the Numerical Methods desktop application.

Run with:  python main.py
"""

import os
import sys

# Make sure the folder containing main.py is on sys.path so the `gui`
# package is found no matter where the command is run from.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication

from gui.main_window import APP_STYLESHEET, MainWindow


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLESHEET)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
