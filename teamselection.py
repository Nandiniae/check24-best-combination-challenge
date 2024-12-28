from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QWidget, QLineEdit, QCompleter, QListWidget, QGridLayout, \
    QPushButton, QListWidgetItem

import offerdisplay as od
import offerselection as os


class TeamSelection(QWidget):
    def __init__(self, windows, start_teams):
        super().__init__()
        if windows.currentWidget():
            windows.removeWidget(windows.currentWidget())
        windows.addWidget(self)
        windows.setCurrentWidget(self)

        self.windows = windows
        self.added_teams_list = start_teams

        layout = QGridLayout()
        self.setLayout(layout)

        self.teams = os.get_teams()

        self.line_input = QLineEdit("Verein")
        completer = QCompleter(self.teams)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.line_input.setCompleter(completer)
        self.line_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.line_input, 1, 0)

        self.added_teams = QListWidget()
        self.added_teams.setStyleSheet("size : 50%")
        self.added_teams.selectedItems()

        for team in self.added_teams_list:
            self.added_teams.addItem(QListWidgetItem(team))

        self.add_button = QPushButton("+")
        self.add_button.setStyleSheet("background-color: green")

        self.add_button.clicked.connect(self.add_team)

        rm_button = QPushButton("-")

        def rm_team():
            item = self.added_teams.takeItem(self.added_teams.currentRow())
            self.added_teams_list.remove(item.text())
            self.added_teams.update()
            if len(self.added_teams_list) == 0:
                self.search.setEnabled(False)

        rm_button.clicked.connect(rm_team)

        layout.addWidget(self.add_button, 1, 1)

        layout.addWidget(self.added_teams, 0, 0)
        layout.addWidget(rm_button, 0, 1, Qt.AlignmentFlag.AlignTop)

        self.search = QPushButton("Suchen")
        self.search.clicked.connect(self.search_window)

        layout.addWidget(self.search)

    def search_window(self):

        od.OfferDisplay(self.windows, self.added_teams_list)

    def add_team(self):
        if self.line_input.text() in self.teams and self.line_input.text() not in self.added_teams_list:
            self.added_teams.addItem(QListWidgetItem(self.line_input.text()))
            self.added_teams_list.append(self.line_input.text())
            self.line_input.clear()
            self.add_button.setStyleSheet("background-color: green")
            self.search.setEnabled(True)
        else:
            self.add_button.setStyleSheet("background-color: red")

    def keyPressEvent(self, a0):
        if a0.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.add_team()
