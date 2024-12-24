from PyQt6.QtWidgets import QApplication, QVBoxLayout, QWidget, QLabel, QLineEdit, QCompleter, QListWidget, QGridLayout, \
    QPushButton, QListWidgetItem, QHBoxLayout
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt
import pandas as pd
import sys

global games
global teams

# line_input.setStyleSheet("padding :150px")

class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.resize(1000, 1000)
        self.setWindowTitle("Team Selector")
        self.setWindowIcon(QIcon("assets/soccer-ball-vector-icon.jpg"))

        layout = QGridLayout()
        self.setLayout(layout)

        # list_layout = QHBoxLayout()
        # list_layout.addStretch(1)
        # layout.addWidget(list_layout,0,0,2,1)


        line_input = QLineEdit("")
        completer = QCompleter(teams)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        line_input.setCompleter(completer)
        line_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(line_input,1,0)

        added_teams = QListWidget()
        added_teams.setStyleSheet("size : 50%")
        test = QListWidgetItem("Test")
        added_teams.addItem(test)
        added_teams.selectedItems()

        add_button = QPushButton("+")
        def add_team():
            added_teams.addItem(QListWidgetItem(line_input.text()))
            line_input.clear()
        add_button.clicked.connect(add_team)

        rm_button = QPushButton("-")

        def rm_team():
            print(added_teams.selectedItems()[0])
            added_teams.takeItem(added_teams.currentRow())
            added_teams.update()

        rm_button.clicked.connect(rm_team)

        layout.addWidget(add_button,1,1)

        layout.addWidget(added_teams,0,0)
        layout.addWidget(rm_button,0,1,Qt.AlignmentFlag.AlignTop)




def main_data():
    global games
    games = pd.read_csv("csv/bc_game.csv")
    global teams
    teams= pd.concat([games["team_home"], games["team_away"]])
    teams = teams.unique()
    main_app()

def main_app():
    app = QApplication([])
    window = Window()
    window.show()
    sys.exit(app.exec())

main_data()