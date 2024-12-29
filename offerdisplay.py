import math

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPalette
from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel, QScrollArea, QVBoxLayout, \
    QFrame, QHBoxLayout, QPushButton, QRadioButton

import offerselection as os
import teamselection as ts
from offerselection import packages


class OfferDisplay(QScrollArea):
    def __init__(self, windows, wanted_teams):
        super().__init__()
        if windows.currentWidget():
            windows.removeWidget(windows.currentWidget())
        windows.addWidget(self)
        windows.setCurrentWidget(self)

        self.wanted_teams = wanted_teams
        self.windows = windows

        self.buttons = {
            # key       0                          1                       2
            #            3
            "interest": ("Was interessiert dich?", ["Live", "Highlights"], self.real_change,
                         dict()),
            "sort": ("Wonach sortieren?", ["Exklusive Spiele", "Turniere"], self.changed,
                     dict()),
            "price": ("Wann zahlen?", ["Jährlich", "Monatlich ⁱ"], self.real_change, {
                "Monatlich ⁱ": "Nimmt bei Diensten ohne Monatliche Zahlung den gesamten jährlichen Preis"})}

        self.buttons_widgets = None
        self.solution = None
        self.more_games = None
        self.last_tournament = None
        self.at_game = None
        self.games_per_package = None
        self.exclusives = None
        self.package_layouts = None
        self.sorted_game_ids = None
        self.sorted_len = None
        self.filtered_games = None
        self.games_layout = None
        self.main_layout = None

        self.show_teams(wanted_teams, {values[0]: values[1][0] for values in self.buttons.values()})

    def team_selection(self):
        ts.TeamSelection(self.windows, self.wanted_teams)

    def real_change(self):
        self.solution = None
        self.changed()

    def changed(self):
        selected_buttons = dict()
        for name, buttons in self.buttons_widgets.items():
            for button in buttons:
                if button.isChecked():
                    selected_buttons[name] = button.text()
        self.buttons_widgets = dict()
        self.show_teams(self.wanted_teams, selected_buttons)

    def add_radio_button(self, name, texts, connected_method, selected_button, layout, tool_tips):
        container = QWidget()
        container_layout = QHBoxLayout()
        container.setLayout(container_layout)
        self.buttons_widgets[name] = []

        container_layout.addWidget(QLabel(name))
        for text in texts:
            button = QRadioButton(text, container)
            if selected_button == text:
                button.setChecked(True)
            button.toggled.connect(connected_method)
            container_layout.addWidget(button)
            if text in tool_tips.keys():
                button.setToolTip(tool_tips[text])
            self.buttons_widgets[name].append(button)
        layout.addWidget(container, alignment=Qt.AlignmentFlag.AlignLeft)

    def show_teams(self, wanted_teams, selected_buttons):
        outer_widget = QWidget()
        main_layout = QVBoxLayout()
        self.main_layout = main_layout
        outer_widget.setLayout(main_layout)

        back = QPushButton("←")
        back.clicked.connect(self.team_selection)
        main_layout.addWidget(back, alignment=Qt.AlignmentFlag.AlignLeft)

        self.buttons_widgets = dict()

        for name, texts, method, tool_tips in self.buttons.values():
            self.add_radio_button(name, texts, method, selected_buttons[name], main_layout, tool_tips)

        if self.solution is None:
            solution = os.sorted_streaming(wanted_teams, selected_buttons[self.buttons["interest"][0]],
                                           selected_buttons[self.buttons["price"][0]], self.buttons)
            self.solution = solution
        else:
            solution = self.solution

        initial_sorted_packages, available_games, solution_ids, games_per_package, filtered_games = solution

        pallet = QPalette()
        filtered_games = filtered_games[filtered_games["id"].isin(available_games)]

        list_widget = QWidget()
        list_layout = QHBoxLayout()
        list_widget.setLayout(list_layout)
        main_layout.addWidget(list_widget)

        max_games = len(available_games)

        sorted_game_ids = []
        exclusives = dict()
        filtered_games.set_index("id", inplace=True, drop=False)

        # get the solution ids sorted
        sorted_packages = [o for o in initial_sorted_packages.index if str(o) in solution_ids]
        if selected_buttons[self.buttons["sort"][0]] == self.buttons["sort"][1][0]:
            already_seen = [x for x in games_per_package[sorted_packages[0]]]
            for i in range(1, len(sorted_packages)):
                new_games = [x for x in games_per_package[sorted_packages[i]] if x not in already_seen]
                exclusives[sorted_packages[i]] = new_games
                sorted_game_ids += new_games
                already_seen += new_games
        # get the rest of the packages
        sorted_packages += [o for o in initial_sorted_packages.index if str(o) not in solution_ids]

        sorted_len = len(sorted_game_ids)
        if selected_buttons[self.buttons["sort"][0]] == self.buttons["sort"][1][0] and sorted_len > 0:
            sorted_game_ids += [x for x in filtered_games["id"] if x not in sorted_game_ids]
        else:
            sorted_game_ids = [x for x in filtered_games["id"]]

        top_spacer_games = QFrame()
        top_spacer_games_layout = QVBoxLayout()
        top_spacer_games.setLayout(top_spacer_games_layout)
        top_spacer_games.setStyleSheet("border-width: 5px; border-style: solid none none none;"
                                       "border-color: " + pallet.base().color().name() + "; border-radius: 12px")
        list_layout.addWidget(top_spacer_games)
        smaller_top_spacer_games = QFrame()
        smaller_top_spacer_games_layout = QVBoxLayout()
        smaller_top_spacer_games.setLayout(smaller_top_spacer_games_layout)
        smaller_top_spacer_games.setStyleSheet("border-width: 1px; border-style: solid none none none;"
                                               "border-color: " + pallet.base().color().name() + "; border-radius: 8px")
        top_spacer_games_layout.addWidget(smaller_top_spacer_games)
        reset_style_sheet = QFrame()
        reset_style_sheet_layout = QVBoxLayout()
        reset_style_sheet.setLayout(reset_style_sheet_layout)
        reset_style_sheet.setStyleSheet("border-style: none;")
        smaller_top_spacer_games_layout.addWidget(reset_style_sheet)
        games_frame = QWidget()
        games_layout = QVBoxLayout()
        games_frame.setLayout(games_layout)
        reset_style_sheet_layout.addWidget(games_frame)

        games_layout.addWidget(QLabel())
        games_layout.addWidget(QLabel())
        games_layout.addWidget(QLabel())
        games_layout.addWidget(QLabel())
        self.games_layout = games_layout
        self.filtered_games = filtered_games
        self.sorted_len = sorted_len
        self.sorted_game_ids = sorted_game_ids
        self.exclusives = exclusives
        self.games_per_package = games_per_package
        self.last_tournament = ""
        self.package_layouts = dict()

        package_grouping = QFrame()
        package_grouping_layout = QGridLayout()
        package_grouping.setLayout(package_grouping_layout)
        package_grouping.setStyleSheet("border: 5px solid purple; border-radius: 12px")
        list_layout.addWidget(package_grouping)

        i = 0
        is_best_package = True
        for offer in sorted_packages:
            if i == len(solution_ids) and is_best_package:
                package_grouping = QFrame()
                package_grouping_layout = QGridLayout()
                package_grouping.setLayout(package_grouping_layout)
                package_grouping.setStyleSheet("border-width: 5px; border-style: solid none none none;"
                                               "border-color: " + pallet.base().color().name() + "; border-radius: 12px")
                list_layout.addWidget(package_grouping)
                i = 0
                is_best_package = False

            package_frame = QFrame()
            package_frame_layout = QVBoxLayout()
            package_frame.setLayout(package_frame_layout)
            package_frame.setStyleSheet("border: 1px solid " + pallet.text().color().name() + "; border-radius: 8px")
            reset_style_sheet = QWidget()
            reset_style_sheet_layout = QVBoxLayout()
            reset_style_sheet.setLayout(reset_style_sheet_layout)
            reset_style_sheet.setStyleSheet("border-style: none")
            package_frame_layout.addWidget(reset_style_sheet)

            item = QLabel(packages.at[offer, "name"])
            reset_style_sheet_layout.addWidget(item)
            if selected_buttons[self.buttons["interest"][0]] == self.buttons["interest"][1][0]:
                item = QLabel("Zeigt " + str(initial_sorted_packages[offer]) + " von " + str(max_games) + " Spielen")
            else:
                item = QLabel(
                    "Zeigt " + str(initial_sorted_packages[offer]) + " von " + str(max_games) + " " +
                    self.buttons["interest"][1][1])
            reset_style_sheet_layout.addWidget(item)

            if not math.isnan(packages.at[offer, "monthly_price_cents"]):
                item = QLabel("Monatlich: {:.2f}€".format(packages.at[offer, "monthly_price_cents"] / 100))
            else:
                item = QLabel("Monatlich: -")
            if selected_buttons[self.buttons["price"][0]] == self.buttons["price"][1][1]:
                item.setStyleSheet("background-color:" + pallet.accent().color().name())
            reset_style_sheet_layout.addWidget(item)

            if not math.isnan(packages.at[offer, "monthly_price_yearly_subscription_in_cents"]):
                item = QLabel("Jährlich: {:.2f}€".format(
                    (packages.at[offer, "monthly_price_yearly_subscription_in_cents"] * 12) / 100))
            else:
                item = QLabel("Jährlich: -")
            if selected_buttons[self.buttons["price"][0]] == self.buttons["price"][1][0]:
                item.setStyleSheet("background-color:" + pallet.accent().color().name() + "; border-radius: 4px")
            reset_style_sheet_layout.addWidget(item)

            self.package_layouts[offer] = reset_style_sheet_layout

            package_grouping_layout.addWidget(package_frame, 0, i)
            i += 1

        self.more_games = QPushButton("       Weitere Spiele       ")
        self.more_games.clicked.connect(self.extend)
        main_layout.addWidget(self.more_games, alignment=Qt.AlignmentFlag.AlignLeft)
        main_layout.addStretch()

        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setWidgetResizable(True)
        self.setWidget(outer_widget)

        self.at_game = 0
        self.extend()

    def extend(self):
        pallet = QPalette()

        for count in range(25):
            if self.at_game == len(self.sorted_game_ids):
                self.main_layout.removeWidget(self.more_games)
                self.more_games.deleteLater()
                self.more_games = None
                return

            game_id = self.sorted_game_ids[self.at_game]
            if self.last_tournament != self.filtered_games.at[
                game_id, "tournament_name"] and self.at_game >= self.sorted_len:
                self.last_tournament = self.filtered_games.at[game_id, "tournament_name"]
                item = QLabel(self.filtered_games.at[game_id, "tournament_name"])
                item.setStyleSheet("background-color:" + pallet.accent().color().name() + "; border-radius: 4px")
                self.games_layout.addWidget(item)
                for offer, back_layout in self.package_layouts.items():
                    back_layout.addWidget(QLabel())

            self.games_layout.addWidget(QLabel(self.filtered_games.at[game_id, "team_home"] +
                                               " - " + self.filtered_games.at[game_id, "team_away"]))
            for offer, back_layout in self.package_layouts.items():
                if game_id in self.games_per_package[offer].values:
                    item = QLabel("✓")
                    if offer in self.exclusives.keys() and game_id in self.exclusives[offer]:
                        item.setStyleSheet(
                            "color:" + pallet.highlight().color().name() + "; border-radius: 4px")
                    back_layout.addWidget(item, alignment=Qt.AlignmentFlag.AlignHCenter)
                else:
                    back_layout.addWidget(QLabel("×"), alignment=Qt.AlignmentFlag.AlignHCenter)

            self.at_game += 1
