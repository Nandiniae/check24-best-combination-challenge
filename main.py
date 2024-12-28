import sys

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QWidget, QStackedLayout

import offerselection as os
import teamselection as ts

global games
global teams


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.resize(1800, 1000)
        self.setWindowTitle("Streaming Vergleich")
        self.setWindowIcon(QIcon("assets/soccer-ball-vector-icon.jpg"))

        windows = QStackedLayout()
        self.setLayout(windows)
        ts.TeamSelection(windows, ["Deutschland", "Bayern München", "Frankreich", "FC Augsburg"])


def main_data():
    global teams
    teams = os.get_teams()
    main_app()


def main_app():
    app = QApplication([])
    window = Window()
    window.show()
    sys.exit(app.exec())


main_data()
