import sys
from typing import Dict, Tuple
from PyQt6.QtGui import QTextCursor, QFont, QColor
from guidedata import GUIDE_DATA
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QComboBox, QPushButton, QTextEdit, QLabel
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPalette
import keyboard

MONTH_ORDER = [4, 5, 6, 7, 8, 9, 10, 11, 12, 1]

MONTH_NAMES = {
    4: "April", 5: "May", 6: "June", 7: "July", 8: "August", 
    9: "September", 10: "October", 11: "November", 12: "December", 
    1: "January"
}

MONTH_DAYS = {
    4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 
    9: 30, 10: 31, 11: 30, 12: 31, 1: 31
}

START_DATE = (4, 9)   
END_DATE = (1, 31)    
DEFAULT_TEXT = "No specific guide data for this date."

def update_guide_text(self):
    current_month = MONTH_ORDER[self.current_month_index]
    key = (current_month, self.current_day)

    raw_content = GUIDE_DATA.get(key, DEFAULT_TEXT)

    content = (
        raw_content
        .replace("<br>", "\n")
        .replace("<b>", "")
        .replace("</b>", "")
    )

    self.text_area.clear()
    cursor = self.text_area.textCursor()

    title_font = QFont("Segoe UI", 11, QFont.Weight.Bold)
    cursor.insertText(
        f"{MONTH_NAMES[current_month]} {self.current_day}\n",
    )
    cursor.setPosition(0)
    cursor.setCharFormat(cursor.charFormat())
    cursor.charFormat().setFont(title_font)

    cursor.movePosition(QTextCursor.MoveOperation.End)

    cursor.insertText("────────────────────\n")

    body_font = QFont("Segoe UI", 10)
    for line in content.splitlines():
        line = line.strip()
        if not line:
            cursor.insertText("\n")
            continue

        if line.lower() in ("after school", "evening", "daytime"):
            section_font = QFont("Segoe UI", 10, QFont.Weight.Bold)
            cursor.insertText(f"\n{line}\n")
            cursor.setCharFormat(cursor.charFormat())
            cursor.charFormat().setFont(section_font)
        else:
            cursor.insertText(f"  {line}\n")
            cursor.setCharFormat(cursor.charFormat())
            cursor.charFormat().setFont(body_font)

    self.text_area.moveCursor(QTextCursor.MoveOperation.Start)

class OverlayWindow(QWidget):
    def __init__(self):
        super().__init__()
        
        self.current_month_index = 0  
        self.current_day = 9         
        
        self.init_ui()
        self.setup_window_behavior()
        self.update_guide_text()

    def setup_window_behavior(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Tool
        )
        
        screen = QApplication.primaryScreen().geometry()
        w_width = int(screen.width() * 0.20)
        w_height = int(screen.height() * 0.25)
        
        x_pos = screen.width() - w_width - 15
        y_pos = 15
        
        self.setGeometry(x_pos, y_pos, w_width, w_height)

        self.setStyleSheet("""
            QWidget {
                background-color: rgba(20, 25, 30, 240); /* Dark Blue-Grey, Semi-Transparent */
                color: #7aace6;
                font-family: 'Segoe UI', sans-serif;
                font-size: 13px;
                border-radius: 8px;
            }
            QComboBox, QPushButton {
                background-color: #2D343C;
                border: 1px solid #4A5561;
                padding: 4px;
                border-radius: 4px;
                color: white;
            }
            QComboBox::drop-down { border: none; }
            QPushButton:hover { background-color: #3E4752; }
            QPushButton:pressed { background-color: #1A1F24; }
            QTextEdit {
                background-color: transparent;
                border: none;
                padding: 5px;
            }
            /* Scrollbar styling for a cleaner look */
            QScrollBar:vertical {
                border: none;
                background: #2D343C;
                width: 8px;
                margin: 0px; 
            }
            QScrollBar::handle:vertical {
                background: #303030;
                min-height: 20px;
                border-radius: 4px;
            }
        """)

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        title = QLabel("Futaba's Guide")
        title.setStyleSheet("font-weight: bold; color: #7aace6; font-size: 14px; letter-spacing: 1px;")
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        
        controls = QHBoxLayout()
        
        self.month_combo = QComboBox()
        for m in MONTH_ORDER:
            self.month_combo.addItem(MONTH_NAMES[m], m)
        self.month_combo.currentIndexChanged.connect(self.on_month_changed)
        controls.addWidget(self.month_combo, 3)
        
        self.day_combo = QComboBox()
        self.populate_days_for_month(START_DATE[1]) 
        self.day_combo.currentIndexChanged.connect(self.on_day_changed)
        controls.addWidget(self.day_combo, 2)
        
        self.btn_next = QPushButton("Next >")
        self.btn_next.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_next.clicked.connect(self.advance_day)
        controls.addWidget(self.btn_next, 2)
        
        layout.addLayout(controls)
        
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        layout.addWidget(self.text_area)
        
        self.setLayout(layout)

    def populate_days_for_month(self, start_day_override=1):
        current_month = self.month_combo.currentData()
        total_days = MONTH_DAYS.get(current_month, 30)
        
        self.day_combo.blockSignals(True)
        self.day_combo.clear()
        
        range_start = 1
        if current_month == START_DATE[0]:
            range_start = START_DATE[1]
            
        for d in range(range_start, total_days + 1):
            self.day_combo.addItem(str(d), d)
            
        self.day_combo.blockSignals(False)
        
        idx = self.day_combo.findData(self.current_day)
        if idx >= 0:
            self.day_combo.setCurrentIndex(idx)
        else:
            self.day_combo.setCurrentIndex(0)
            self.current_day = self.day_combo.currentData()

    def on_month_changed(self):
        self.current_month_index = self.month_combo.currentIndex()
        self.populate_days_for_month()
        self.update_guide_text()

    def on_day_changed(self):
        val = self.day_combo.currentData()
        if val is not None:
            self.current_day = val
            self.update_guide_text()

    def advance_day(self):
        """Handles date math and month rollover."""
        current_month = MONTH_ORDER[self.current_month_index]
        max_days = MONTH_DAYS[current_month]
        
        if self.current_day < max_days:
            self.current_day += 1
            idx = self.day_combo.findData(self.current_day)
            self.day_combo.setCurrentIndex(idx)
        else:
            if self.current_month_index < len(MONTH_ORDER) - 1:
                self.current_month_index += 1
                self.month_combo.setCurrentIndex(self.current_month_index)
                
                self.current_day = 1
                self.populate_days_for_month()
                
                idx = self.day_combo.findData(1)
                self.day_combo.setCurrentIndex(idx)

    def update_guide_text(self):
        current_month = MONTH_ORDER[self.current_month_index]
        key = (current_month, self.current_day)
        
        content = GUIDE_DATA.get(key, DEFAULT_TEXT)
        
        html = f"""
        <h3 style='margin:0; color:#82AAFF;'>{MONTH_NAMES[current_month]} {self.current_day}</h3>
        <hr style='background-color:#444; height:1px; border:none;'>
        <p style='line-height:1.4;'>{content}</p>
        """
        self.text_area.setHtml(html)

    def toggle_overlay(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()
            self.activateWindow()

def main():
    app = QApplication(sys.argv)
    
    overlay = OverlayWindow()
    overlay.show()
    
    try:
        keyboard.add_hotkey('ctrl+shift+z', lambda: overlay.toggle_overlay())
        print("Overlay Running.")
        print("Press 'Ctrl + Shift + Z' to toggle visibility.")
    except Exception as e:
        print(f"Error registering hotkey: {e}")

    sys.exit(app.exec())

if __name__ == "__main__":
    main()