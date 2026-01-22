import sys
from typing import Dict, Tuple
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QComboBox, QPushButton, QTextEdit, QLabel, QStackedWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QTextCursor, QFont, QTextCharFormat, QColor
from pynput import keyboard 

try:
    from guidedata import GUIDE_DATA
    from socialdata import SOCIAL_LINK_DATA
except ImportError as e:
    print(f"Error: Could not find data files. Ensure guidedata.py and socialdata.py exist. {e}")
    GUIDE_DATA = {}
    SOCIAL_LINK_DATA = {}

MONTH_ORDER = [4, 5, 6, 7, 8, 9, 10, 11, 12, 1]
MONTH_NAMES = {
    4: "April", 5: "May", 6: "June", 7: "July", 8: "August", 
    9: "September", 10: "October", 11: "November", 12: "December", 1: "January"
}
MONTH_DAYS = {
    4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31, 1: 31
}
START_DATE = (4, 9)
DEFAULT_TEXT = "No specific guide data for this date."

class OverlayWindow(QWidget):
    def __init__(self):
        super().__init__()
        
        self.current_month_index = 0
        self.current_day = 9
        
        self.init_ui()
        self.setup_window_behavior()
        self.update_view() 

    def setup_window_behavior(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Tool
        )
        
        screen = QApplication.primaryScreen().geometry()
        w_width = int(screen.width() * 0.20)
        w_height = int(screen.height() * 0.25)
        self.setGeometry(screen.width() - w_width - 15, 15, w_width, w_height)

        self.setStyleSheet("""
            QWidget {
                background-color: rgba(20, 25, 30, 240);
                color: #cff0c5;
                font-family: 'Segoe UI', sans-serif;
                font-size: 14px;
                border-radius: 8px;
            }
            QComboBox, QPushButton {
                background-color: #2d3c31;
                border: 1px solid #4A5561;
                padding: 4px;
                border-radius: 4px;
                color: white;
            }
            QComboBox::drop-down { border: none; }
            QPushButton:hover { background-color: #3E4752; }
            QTextEdit { background-color: transparent; border: none; padding: 5px; }
            QScrollBar:vertical { border: none; background: #2d3c31; width: 8px; margin: 0px; }
            QScrollBar::handle:vertical { background: #303030; min-height: 20px; border-radius: 4px; }
        """)

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        title = QLabel("Futaba's Guide")
        title.setStyleSheet("font-weight: bold; color: #1fb622; font-size: 15px; letter-spacing: 1px;")
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Daily Guide", "Social Links"])
        self.mode_combo.currentIndexChanged.connect(self.on_mode_changed)
        layout.addWidget(self.mode_combo)
        
        self.daily_container = QWidget()
        daily_layout = QHBoxLayout(self.daily_container)
        daily_layout.setContentsMargins(0, 0, 0, 0)

        self.month_combo = QComboBox()
        for m in MONTH_ORDER:
            self.month_combo.addItem(MONTH_NAMES[m], m)
        self.month_combo.currentIndexChanged.connect(self.on_month_changed)
        
        self.day_combo = QComboBox()
        self.populate_days_for_month()
        self.day_combo.currentIndexChanged.connect(self.on_day_changed)
        
        self.btn_next = QPushButton("Next >")
        self.btn_next.clicked.connect(self.advance_day)
        
        daily_layout.addWidget(self.month_combo, 3)
        daily_layout.addWidget(self.day_combo, 2)
        daily_layout.addWidget(self.btn_next, 2)
        layout.addWidget(self.daily_container)

        self.slink_container = QWidget()
        slink_layout = QHBoxLayout(self.slink_container)
        slink_layout.setContentsMargins(0, 0, 0, 0)

        self.arcana_combo = QComboBox()
        self.arcana_combo.addItems(SOCIAL_LINK_DATA.keys())
        self.arcana_combo.currentTextChanged.connect(self.on_arcana_changed)

        self.char_combo = QComboBox()
        self.char_combo.currentTextChanged.connect(self.on_char_changed)

        self.rank_combo = QComboBox()
        self.rank_combo.currentTextChanged.connect(self.update_view)

        slink_layout.addWidget(self.arcana_combo, 2)
        slink_layout.addWidget(self.char_combo, 2)
        slink_layout.addWidget(self.rank_combo, 2)
        layout.addWidget(self.slink_container)
        self.slink_container.hide() 
        
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        layout.addWidget(self.text_area)
        
        self.setLayout(layout)


    def on_mode_changed(self):
        is_daily = self.mode_combo.currentText() == "Daily Guide"
        self.daily_container.setVisible(is_daily)
        self.slink_container.setVisible(not is_daily)
        if not is_daily:
            self.on_arcana_changed()
        self.update_view()

    def on_arcana_changed(self):
        arcana = self.arcana_combo.currentText()
        self.char_combo.clear()
        if arcana in SOCIAL_LINK_DATA:
            self.char_combo.addItems(SOCIAL_LINK_DATA[arcana].keys())
        self.on_char_changed()

    def on_char_changed(self):
        arcana = self.arcana_combo.currentText()
        char = self.char_combo.currentText()
        self.rank_combo.clear()
        if arcana in SOCIAL_LINK_DATA and char in SOCIAL_LINK_DATA[arcana]:
            self.rank_combo.addItems(SOCIAL_LINK_DATA[arcana][char].keys())

    def populate_days_for_month(self):
        current_month = self.month_combo.currentData()
        total_days = MONTH_DAYS.get(current_month, 30)
        self.day_combo.blockSignals(True)
        self.day_combo.clear()
        range_start = START_DATE[1] if current_month == START_DATE[0] else 1
        for d in range(range_start, total_days + 1):
            self.day_combo.addItem(str(d), d)
        self.day_combo.blockSignals(False)

    def on_month_changed(self):
        self.current_month_index = self.month_combo.currentIndex()
        self.populate_days_for_month()
        self.update_view()

    def on_day_changed(self):
        val = self.day_combo.currentData()
        if val is not None:
            self.current_day = val
            self.update_view()

    def advance_day(self):
        current_month = MONTH_ORDER[self.current_month_index]
        if self.current_day < MONTH_DAYS[current_month]:
            self.current_day += 1
        else:
            if self.current_month_index < len(MONTH_ORDER) - 1:
                self.current_month_index += 1
                self.month_combo.setCurrentIndex(self.current_month_index)
                self.current_day = 1
        
        self.populate_days_for_month()
        idx = self.day_combo.findData(self.current_day)
        self.day_combo.setCurrentIndex(idx if idx >= 0 else 0)

    def update_view(self):
        if self.mode_combo.currentText() == "Daily Guide":
            self.render_daily_guide()
        else:
            self.render_social_link()

    def render_daily_guide(self):
        current_month = MONTH_ORDER[self.current_month_index]
        key = (current_month, self.current_day)
        raw_content = GUIDE_DATA.get(key, DEFAULT_TEXT)

        content = raw_content.replace("<br>", "\n").replace("<b>", "").replace("</b>", "")

        self.text_area.clear()
        cursor = self.text_area.textCursor()

        fmt = QTextCharFormat()
        fmt.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        fmt.setForeground(QColor("#1C9E61"))
        cursor.setCharFormat(fmt)
        cursor.insertText(f"{MONTH_NAMES[current_month]} {self.current_day}\n")

        fmt.setFont(QFont("Segoe UI", 10, QFont.Weight.Normal))
        fmt.setForeground(QColor("#2d3c31"))
        cursor.setCharFormat(fmt)
        cursor.insertText("────────────────────\n")

        body_fmt = QTextCharFormat()
        body_fmt.setFont(QFont("Segoe UI", 10))
        body_fmt.setForeground(QColor("#cff0c5"))
        
        for line in content.splitlines():
            line = line.strip()
            if any(x in line.lower() for x in ["after school", "evening", "daytime"]):
                fmt.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                cursor.setCharFormat(fmt)
                cursor.insertText(f"\n{line}\n")
            else:
                cursor.setCharFormat(body_fmt)
                cursor.insertText(f" • {line}\n")

    def render_social_link(self):
        arcana = self.arcana_combo.currentText()
        char = self.char_combo.currentText()
        rank = self.rank_combo.currentText()
        
        if not arcana or not char or not rank: return

        self.text_area.clear()
        cursor = self.text_area.textCursor()

        fmt = QTextCharFormat()
        fmt.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        fmt.setForeground(QColor("#1fb622"))
        cursor.setCharFormat(fmt)
        cursor.insertText(f"{arcana}: {char}\n")

        fmt.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        fmt.setForeground(QColor("#A1FF66"))
        cursor.setCharFormat(fmt)
        cursor.insertText(f"{rank}\n")

        fmt.setFont(QFont("Segoe UI", 10, QFont.Weight.Normal))
        fmt.setForeground(QColor("#4C614A"))
        cursor.setCharFormat(fmt)
        cursor.insertText("────────────────────\n")

        content = SOCIAL_LINK_DATA[arcana][char].get(rank, "No data.")
        body_fmt = QTextCharFormat()
        body_fmt.setFont(QFont("Segoe UI", 10))
        body_fmt.setForeground(QColor("#cff0c5"))
        cursor.setCharFormat(body_fmt)
        cursor.insertText(content)
        
        self.text_area.moveCursor(QTextCursor.MoveOperation.Start)

    def toggle_overlay(self):
        if self.isVisible(): self.hide()
        else:
            self.show()
            self.raise_()
            self.activateWindow()

def main():
    app = QApplication(sys.argv)
    overlay = OverlayWindow()
    overlay.show()

    def on_activate():
        overlay.toggle_overlay()

    hotkey = keyboard.GlobalHotKeys({
        '<ctrl>+<shift>+z': on_activate
    })
    
    hotkey.start()
    
    print("Overlay Running.")
    print("Press 'Ctrl + Shift + Z' to toggle visibility.")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()