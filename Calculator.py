import sys
import os
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QGridLayout, QPushButton, QVBoxLayout
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon, QPixmap, QPainter, QBrush

DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")


def img(name):
    return os.path.join(DESKTOP, name)

def round_pixmap(path, size=55):
    original = QPixmap(path).scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    result = QPixmap(size, size)
    result.fill(Qt.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setBrush(QBrush(original))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(0, 0, size, size)
    painter.end()
    return QIcon(result)

BG       = "#F2C5D4"
NUM_BTN  = "#f5c8d4"
FUNC_BTN = "#e8b4c0"
OP_BTN   = "#d4848f"
EQ_BTN   = "#c06070"
TEXT     = "#1a0a0e"
TEXT_EQ  = "#fff0f3"

def darken(hex_color):
    r = max(0, int(hex_color[1:3], 16) - 25)
    g = max(0, int(hex_color[3:5], 16) - 25)
    b = max(0, int(hex_color[5:7], 16) - 25)
    return f"#{r:02x}{g:02x}{b:02x}"

STYLE_BASE = """
    QPushButton {{
        background-color: {bg};
        color: {fg};
        border-radius: 36px;
        font-size: 22px;
        font-weight: bold;
        border: 2px solid {border};
    }}
    QPushButton:pressed {{
        background-color: {press};
    }}
"""

ICONS = {
    "0":  "0.PNG",
    "1":  "1.PNG",
    "2":  "2.PNG",
    "3":  "3.PNG",
    "4":  "4.PNG",
    "5":  "5.PNG",
    "6":  "6.PNG",
    "7":  "7.PNG",
    "8":  "8.PNG",
    "9":  "9.PNG",
    "AC": "AC.PNG",
    "⌫":  "C.PNG",
    "+":  "+.PNG",
    "−":  "-.PNG",
    "×":  "*.PNG",
    "÷":  "D.PNG",
    "%":  "%.PNG",
    "=":  "=.PNG",
    ".":  "Dot.PNG",
}

class Calculator(QWidget):
    def __init__(self):
        super().__init__()
        self.current   = "0"
        self.previous  = None
        self.operator  = None
        self.just_calc = False
        self.expr      = ""

        self.setWindowTitle("Soe's Calculator")
        self.setStyleSheet(f"background-color: {BG};")
        self.setFixedWidth(380)
        self.build_ui()

    def build_ui(self):
        main = QVBoxLayout()
        main.setContentsMargins(24, 28, 24, 28)
        main.setSpacing(10)
        self.setLayout(main)

        self.expr_lbl = QLabel("")
        self.expr_lbl.setAlignment(Qt.AlignRight)
        self.expr_lbl.setStyleSheet("color: #b07080; background: transparent;")
        self.expr_lbl.setFont(QFont("Helvetica", 16))
        main.addWidget(self.expr_lbl)

        self.res_lbl = QLabel("0")
        self.res_lbl.setAlignment(Qt.AlignRight)
        self.res_lbl.setStyleSheet(f"color: {TEXT}; background: transparent;")
        self.res_lbl.setFont(QFont("Helvetica", 58, QFont.Bold))
        main.addWidget(self.res_lbl)

        grid = QGridLayout()
        grid.setSpacing(12)
        main.addLayout(grid)

        layout = [
            [("AC", FUNC_BTN, TEXT, 1), ("⌫",  FUNC_BTN, TEXT, 1),
             ("%",  FUNC_BTN, TEXT, 1), ("÷",  OP_BTN,   TEXT, 1)],
            [("7",  NUM_BTN,  TEXT, 1), ("8",  NUM_BTN,  TEXT, 1),
             ("9",  NUM_BTN,  TEXT, 1), ("×",  OP_BTN,   TEXT, 1)],
            [("4",  NUM_BTN,  TEXT, 1), ("5",  NUM_BTN,  TEXT, 1),
             ("6",  NUM_BTN,  TEXT, 1), ("−",  OP_BTN,   TEXT, 1)],
            [("1",  NUM_BTN,  TEXT, 1), ("2",  NUM_BTN,  TEXT, 1),
             ("3",  NUM_BTN,  TEXT, 1), ("+",  OP_BTN,   TEXT, 1)],
            [("0",  NUM_BTN,  TEXT, 2), (".",  NUM_BTN,  TEXT, 1),
             ("=",  EQ_BTN,  TEXT_EQ, 1)],
        ]

        for row_i, row in enumerate(layout):
            col_i = 0
            for (label, color, fg, span) in row:
                btn = QPushButton()
                btn.setFixedHeight(72)
                btn.setFixedWidth(156 if span == 2 else 72)
                btn.setStyleSheet(STYLE_BASE.format(
                    bg=color,
                    fg=fg,
                    press=darken(color),
                    border=darken(color)
                ))

                if label in ICONS:
                    icon_path = img(ICONS[label])
                    if os.path.exists(icon_path):
                        btn.setIcon(round_pixmap(icon_path, 55))
                        btn.setIconSize(QSize(55, 55))
                    else:
                        btn.setText(label)
                else:
                    btn.setText(label)

                btn.clicked.connect(lambda checked, l=label: self.on_btn(l))
                grid.addWidget(btn, row_i, col_i, 1, span)
                col_i += span

    def on_btn(self, label):
        if label.isdigit() or label == ".":
            self.input_digit(label)
        elif label in ["÷", "×", "−", "+"]:
            self.set_op(label)
        elif label == "=":
            self.calculate()
        elif label == "AC":
            self.clear()
        elif label == "⌫":
            self.backspace()
        elif label == "%":
            self.percent()

    def update_display(self):
        txt = self.current
        size = 58 if len(txt) < 10 else (44 if len(txt) < 13 else 32)
        self.res_lbl.setFont(QFont("Helvetica", size, QFont.Bold))
        self.res_lbl.setText(txt)
        self.expr_lbl.setText(self.expr)

    def input_digit(self, ch):
        if self.just_calc:
            self.current = ch if ch != "." else "0."
            self.just_calc = False
        elif ch == "." and "." in self.current:
            return
        elif self.current == "0" and ch != ".":
            self.current = ch
        elif len(self.current) < 12:
            self.current += ch
        self.update_display()

    def backspace(self):
        if self.just_calc:
            return
        if len(self.current) > 1:
            self.current = self.current[:-1]
            if self.current == "-":
                self.current = "0"
        else:
            self.current = "0"
        self.update_display()

    def set_op(self, op):
        if self.operator and not self.just_calc:
            self.compute()
        self.previous = float(self.current)
        self.operator = op
        self.expr = self.current + " " + op
        self.just_calc = True
        self.update_display()

    def compute(self):
        if self.previous is None or self.operator is None:
            return
        b = float(self.current)
        a = self.previous
        if   self.operator == "+": r = a + b
        elif self.operator == "−": r = a - b
        elif self.operator == "×": r = a * b
        elif self.operator == "÷":
            r = "Error" if b == 0 else a / b
        if r != "Error":
            r = round(r, 10)
            self.current = str(int(r)) if r == int(r) else str(r)
        else:
            self.current = "Error"

    def calculate(self):
        if not self.operator:
            return
        self.expr += f" {self.current} ="
        self.compute()
        self.operator = None
        self.previous = None
        self.just_calc = True
        self.update_display()

    def clear(self):
        self.current = "0"
        self.previous = None
        self.operator = None
        self.just_calc = False
        self.expr = ""
        self.update_display()

    def percent(self):
        if self.current not in ["0", "Error"]:
            v = float(self.current) / 100
            self.current = str(int(v)) if v == int(v) else str(v)
        self.update_display()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    calc = Calculator()
    calc.show()
    sys.exit(app.exec_())
