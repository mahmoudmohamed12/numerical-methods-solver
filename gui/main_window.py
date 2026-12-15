"""Main application window: sidebar navigation + stacked workspace pages."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget,
    QVBoxLayout, QWidget,
)

from .pages import LinearSystemsPage, RootFindingPage

APP_STYLESHEET = """
* {
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
    color: #1f2937;
}
QMainWindow, QWidget { background-color: #f7f8fa; }
QGroupBox {
    background-color: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 10px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: #374151;
}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QTableWidget {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 4px 8px;
    min-height: 24px;
    selection-background-color: #dbeafe;
    selection-color: #111827;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus,
QTableWidget:focus { border: 1px solid #2563eb; }
QPushButton {
    background-color: #2563eb;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-weight: 600;
}
QPushButton:hover { background-color: #1d4ed8; }
QPushButton:pressed { background-color: #1e40af; }
QPushButton:disabled { background-color: #9ca3af; }
QCheckBox { spacing: 6px; }
QTableWidget {
    gridline-color: #e5e7eb;
    alternate-background-color: #f9fafb;
}
QHeaderView::section {
    background-color: #f3f4f6;
    border: none;
    border-bottom: 1px solid #e5e7eb;
    border-right: 1px solid #e5e7eb;
    padding: 6px;
    font-weight: 600;
}
QSplitter::handle { background-color: #e5e7eb; }
/* ----- sidebar ----- */
#Sidebar {
    background-color: #ffffff;
    border-right: 1px solid #e5e7eb;
}
#AppTitle {
    font-size: 17px;
    font-weight: 700;
    color: #111827;
    padding: 18px 16px 4px 16px;
}
#AppSubtitle {
    color: #6b7280;
    padding: 0 16px 14px 16px;
}
#NavButton {
    background-color: transparent;
    color: #4b5563;
    border: none;
    border-radius: 6px;
    text-align: left;
    padding: 10px 16px;
    margin: 2px 10px;
    font-weight: 600;
}
#NavButton:hover { background-color: #f3f4f6; }
#NavButton:checked {
    background-color: #e8eefc;
    color: #1d4ed8;
}
#SideFooter {
    color: #9ca3af;
    padding: 10px 16px;
}
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Numerical Methods Solver")
        self.resize(1240, 800)

        central = QWidget()
        self.setCentralWidget(central)
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._build_sidebar())

        divider = QFrame()
        divider.setFrameShape(QFrame.VLine)
        divider.setStyleSheet("color: #e5e7eb;")
        outer.addWidget(divider)

        self.stack = QStackedWidget()
        self.root_page = RootFindingPage()
        self.linear_page = LinearSystemsPage()
        self.stack.addWidget(self.root_page)
        self.stack.addWidget(self.linear_page)
        outer.addWidget(self.stack, 1)

        self.nav_buttons[0].setChecked(True)

    def _build_sidebar(self):
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(215)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("Numerical Methods")
        title.setObjectName("AppTitle")
        layout.addWidget(title)
        subtitle = QLabel("Root finding & linear systems")
        subtitle.setObjectName("AppSubtitle")
        layout.addWidget(subtitle)

        self.nav_buttons = []
        for index, text in enumerate(("Root Finding", "Linear Systems")):
            button = QPushButton(text)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.clicked.connect(self._make_nav_handler(index))
            self.nav_buttons.append(button)
            layout.addWidget(button)

        layout.addStretch(1)
        footer = QLabel("PySide6 GUI")
        footer.setObjectName("SideFooter")
        layout.addWidget(footer)
        return sidebar

    def _make_nav_handler(self, index):
        def handler(checked=False):
            self._switch_page(index)

        return handler

    def _switch_page(self, index):
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
        self.stack.setCurrentIndex(index)
