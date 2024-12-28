import math
import time

import pandas as pd
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPalette
from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel, QScrollArea, QVBoxLayout, \
    QFrame, QHBoxLayout, QPushButton, QRadioButton

import offerselection as os
import teamselection as ts
from offerselection import packages


class OfferDisplay(QScrollArea):
    def __init__(self, windows, teams):
        super().__init__()

        self.more_games = None
        self.last_tournament = None
        self.at_game = None
        self.games_per_package = None
        self.exclusives = None
        self.layouts = dict()
        self.sorted_game_ids = None
        self.sorted_len = None
        self.filtered_games = None
        self.games_layout = None
        self.layout = None
        if windows.currentWidget():
            windows.removeWidget(windows.currentWidget())
        windows.addWidget(self)
        windows.setCurrentWidget(self)

        self.added_teams_list = teams
        self.windows = windows

        self.buttons = []
        self.solutions = None

        self.show_teams(teams, "Live", "Exklusive Spiele", "Jährlich")

    def team_selection(self):
        ts.TeamSelection(self.windows, self.added_teams_list)

    def real_change(self):
        self.solutions = None
        self.changed()

    def changed(self):
        if self.buttons[0].isChecked():
            what_game_selected = "Live"
        else:
            what_game_selected = "Highlights"
        if self.buttons[2].isChecked():
            sorting_selected = "Exklusive Spiele"
        else:
            sorting_selected = "Turniere"
        if self.buttons[4].isChecked():
            pricing_selected = "Jährlich"
        else:
            pricing_selected = "Monatlich ⁱ"
        self.buttons = []
        self.show_teams(self.added_teams_list, what_game_selected, sorting_selected, pricing_selected)

    def show_teams(self, teams, what_game_selected, sorting_selected, pricing_selected):
        start = time.perf_counter()

        widget = QWidget()
        layout = QVBoxLayout()
        self.layout = layout
        widget.setLayout(layout)

        back = QPushButton("←")
        back.clicked.connect(self.team_selection)
        layout.addWidget(back, alignment=Qt.AlignmentFlag.AlignLeft)

        what_games = QWidget()
        what_games_lay = QHBoxLayout()
        what_games.setLayout(what_games_lay)

        what_games_lay.addWidget(QLabel("Was interessiert dich?"))
        live_button = QRadioButton("Live", what_games)
        highlights_button = QRadioButton("Highlights", what_games)

        if what_game_selected == live_button.text():
            live_button.setChecked(True)
        elif what_game_selected == highlights_button.text():
            highlights_button.setChecked(True)

        live_button.toggled.connect(self.real_change)
        highlights_button.toggled.connect(self.real_change)
        what_games_lay.addWidget(live_button)
        what_games_lay.addWidget(highlights_button)
        layout.addWidget(what_games, alignment=Qt.AlignmentFlag.AlignLeft)
        self.buttons += [live_button, highlights_button]

        sorting = QWidget()
        sorting_lay = QHBoxLayout()
        sorting.setLayout(sorting_lay)

        sorting_lay.addWidget(QLabel("Wonach sortieren?"))
        exklusiv_button = QRadioButton("Exklusive Spiele", sorting)
        tournament_button = QRadioButton("Turniere", sorting)

        if sorting_selected == exklusiv_button.text():
            exklusiv_button.setChecked(True)
        elif sorting_selected == tournament_button.text():
            tournament_button.setChecked(True)

        exklusiv_button.toggled.connect(self.changed)
        tournament_button.toggled.connect(self.changed)
        sorting_lay.addWidget(exklusiv_button)
        sorting_lay.addWidget(tournament_button)
        layout.addWidget(sorting, alignment=Qt.AlignmentFlag.AlignLeft)
        self.buttons += [exklusiv_button, tournament_button]

        price = QWidget()
        price_lay = QHBoxLayout()
        price.setLayout(price_lay)

        price_lay.addWidget(QLabel("Wann zahlen?"))
        yearly_button = QRadioButton("Jährlich", price)
        monthly_button = QRadioButton("Monatlich ⁱ", price)
        monthly_button.setToolTip("Nimmt bei Diensten ohne Monatliche Zahlung den gesamten jährlichen Preis")

        if pricing_selected == yearly_button.text():
            yearly_button.setChecked(True)
        elif pricing_selected == monthly_button.text():
            monthly_button.setChecked(True)

        yearly_button.toggled.connect(self.real_change)
        monthly_button.toggled.connect(self.real_change)
        price_lay.addWidget(yearly_button)
        price_lay.addWidget(monthly_button)
        layout.addWidget(price, alignment=Qt.AlignmentFlag.AlignLeft)
        self.buttons += [yearly_button, monthly_button]

        if self.solutions is None:
            solutions = os.sorted_streaming(teams, what_game_selected, pricing_selected)
            self.solutions = solutions
        else:
            solutions = self.solutions

        print(str(time.perf_counter() - start) + "sol")

        sorted_packages, available_games, solution_ids, games_per_package, filtered_games = solutions

        pallet = QPalette()
        filtered_games = filtered_games[filtered_games["id"].isin(available_games)]

        list_widget = QWidget()
        list_layout = QHBoxLayout()
        list_widget.setLayout(list_layout)
        layout.addWidget(list_widget)

        max_games = len(available_games)

        sorted_game_ids = []
        sorted_game_ids_bol = False
        exclusives = dict()
        filtered_games.set_index("id", inplace=True, drop=False)

        offers = [o for o in sorted_packages.index if str(o) in solution_ids]
        if sorting_selected == "Exklusive Spiele":
            already_seen = games_per_package[offers[0]]
            if len(offers) > 1:
                for i in range(1, len(offers)):
                    new_games = games_per_package[offers[i]].drop(already_seen.values, errors="ignore")
                    exclusives[offers[i]] = new_games
                    if not sorted_game_ids_bol:
                        sorted_game_ids = new_games
                        sorted_game_ids_bol = True
                    else:
                        sorted_game_ids = pd.concat([sorted_game_ids, new_games])
                    already_seen = pd.concat([already_seen, new_games])
        offers += [o for o in sorted_packages.index if str(o) not in solution_ids]

        sorted_len = len(sorted_game_ids)
        if sorting_selected == "Exklusive Spiele" and sorted_len > 0:
            sorted_game_ids = pd.concat(
                [sorted_game_ids, filtered_games["id"].drop(sorted_game_ids.values, errors="ignore")])
        else:
            sorted_game_ids = filtered_games["id"]

        sorted_game_ids.reset_index(inplace=True, drop=True)

        outer_layer = QFrame()
        outer_lay = QVBoxLayout()
        outer_layer.setLayout(outer_lay)
        outer_layer.setStyleSheet("border-width: 5px; border-style: solid none none none;"
                                  "border-color: " + pallet.base().color().name() + "; border-radius: 12px")
        list_layout.addWidget(outer_layer)
        inner_layer = QFrame()
        inner_lay = QVBoxLayout()
        inner_layer.setLayout(inner_lay)
        inner_layer.setStyleSheet("border-width: 1px; border-style: solid none none none;"
                                  "border-color: " + pallet.base().color().name() + "; border-radius: 8px")
        outer_lay.addWidget(inner_layer)
        inner_frame = QFrame()
        inner_fra_lay = QVBoxLayout()
        inner_frame.setLayout(inner_fra_lay)
        inner_frame.setStyleSheet("border-style: none;")
        inner_lay.addWidget(inner_frame)
        games_frame = QWidget()
        games_layout = QVBoxLayout()
        games_frame.setLayout(games_layout)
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
        self.layouts = dict()

        inner_fra_lay.addWidget(games_frame)

        package = QFrame()
        package.setStyleSheet("border: 5px solid purple; border-radius: 12px")
        package_layout = QGridLayout()
        package.setLayout(package_layout)
        list_layout.addWidget(package)

        i = 0
        is_package = True
        for offer in offers:
            if i == len(solution_ids) and is_package:
                package = QFrame()
                package.setStyleSheet("border-width: 5px; border-style: solid none none none;"
                                      "border-color: " + pallet.base().color().name() + "; border-radius: 12px")
                package_layout = QGridLayout()
                package.setLayout(package_layout)
                list_layout.addWidget(package)
                i = 0
                is_package = False

            border = QFrame()
            border.setStyleSheet("border: 1px solid " + pallet.text().color().name() + "; border-radius: 8px")

            back_layout = QVBoxLayout()
            border.setLayout(back_layout)
            background = QWidget()
            back_layout.addWidget(background)
            back_layout = QVBoxLayout()
            background.setLayout(back_layout)

            item = QLabel(packages.at[offer, "name"])
            background.setStyleSheet("border-style: none")
            back_layout.addWidget(item)
            if what_game_selected == "Live":
                item = QLabel("Zeigt " + str(sorted_packages[offer]) + " von " + str(max_games) + " Spielen")
            else:
                item = QLabel(
                    "Zeigt " + str(sorted_packages[offer]) + " von " + str(max_games) + " " + what_game_selected)
            back_layout.addWidget(item)

            if not math.isnan(packages.at[offer, "monthly_price_cents"]):
                item = QLabel("Monatlich: {:.2f}€".format(packages.at[offer, "monthly_price_cents"] / 100))
            else:
                item = QLabel("Monatlich: -")
            if pricing_selected != "Jährlich":
                item.setStyleSheet("background-color:" + pallet.accent().color().name())
            back_layout.addWidget(item)

            if not math.isnan(packages.at[offer, "monthly_price_yearly_subscription_in_cents"]):
                item = QLabel("Jährlich: {:.2f}€".format(
                    (packages.at[offer, "monthly_price_yearly_subscription_in_cents"] * 12) / 100))
            else:
                item = QLabel("Jährlich: -")
            if pricing_selected == "Jährlich":
                item.setStyleSheet("background-color:" + pallet.accent().color().name() + "; border-radius: 4px")
            back_layout.addWidget(item)

            self.layouts[offer] = back_layout

            package_layout.addWidget(border, 0, i)
            i += 1

        self.more_games = QPushButton("       Weitere Spiele       ")
        self.more_games.clicked.connect(self.extend)
        layout.addWidget(self.more_games, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addStretch()

        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setWidgetResizable(True)
        self.setWidget(widget)

        self.at_game = 0
        self.extend()

        print(str(time.perf_counter() - start) + "End")

    def extend(self):
        pallet = QPalette()

        for count in range(25):
            if self.at_game == len(self.sorted_game_ids):
                self.layout.removeWidget(self.more_games)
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
                for offer, back_layout in self.layouts.items():
                    back_layout.addWidget(QLabel())

            self.games_layout.addWidget(QLabel(self.filtered_games.at[game_id, "team_home"] +
                                               " - " + self.filtered_games.at[game_id, "team_away"]))
            for offer, back_layout in self.layouts.items():
                pass
                if game_id in self.games_per_package[offer].values:
                    item = QLabel("V")
                    if offer in self.exclusives.keys() and game_id in self.exclusives[offer].values:
                        item.setStyleSheet(
                            "color:" + pallet.highlight().color().name() + "; border-radius: 4px")
                    back_layout.addWidget(item, alignment=Qt.AlignmentFlag.AlignHCenter)
                else:
                    back_layout.addWidget(QLabel("X"), alignment=Qt.AlignmentFlag.AlignHCenter)

            self.at_game += 1
