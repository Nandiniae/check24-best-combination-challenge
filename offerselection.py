import math
import time
from ortools.init.python import init
from ortools.linear_solver import pywraplp

import pandas as pd
import numpy as np


def get_teams():
    return teams


def sorted_streaming(want_teams, what_game_selected,pricing_selected):
    global games
    start = time.perf_counter()
    what_game_selected = what_game_selected.lower()
    if pricing_selected == "Jährlich":
        pricing_selected = "monthly_price_yearly_subscription_in_cents"
    else:
        pricing_selected = "monthly_price_cents"
    filtered_games = games[games["team_home"].isin(want_teams) | games["team_away"].isin(want_teams)]
    unavailable_games = []
    available_games = []
    for game in filtered_games["id"].unique():
        for_game = offers[offers["game_id"] == game]
        if for_game[what_game_selected].sum() == 0:
            unavailable_games.append(game)
        else:
            available_games.append(game)
    filtered_offers = offers[offers["game_id"].isin(available_games)]

    sorted_packages = filtered_offers[filtered_offers[what_game_selected] == 1]["streaming_package_id"].value_counts()
    games_per_package = dict()
    for package in sorted_packages.index:
        games_package = filtered_offers[(filtered_offers[what_game_selected] == 1) &
                                        (filtered_offers["streaming_package_id"] == package)]["game_id"]
        games_per_package[package] = games_package

    solver: pywraplp.Solver = pywraplp.Solver.CreateSolver("GLOP")
    if not solver:
        print("Could not create solver GLOP")
        return

    ints = []
    ints_id = dict()
    func = False
    for package_id in sorted_packages.index:
        var_int = solver.IntVar(0, 1, str(package_id))
        ints.append(var_int)
        ints_id[package_id] = var_int
        if not func:
            func = packages_1c.at[package_id, pricing_selected] * var_int
        else:
            func = func + packages_1c.at[package_id, pricing_selected] * var_int

    solver.Minimize(func)
    for game in available_games:
        for_game = filtered_offers[filtered_offers["game_id"] == game]
        func = False
        for offer_values in for_game.values:
            if what_game_selected == "live":
                is_live = offer_values[2]
            else:
                is_live = offer_values[3]
            if is_live == 1:
                if not func:
                    func = ints_id[offer_values[1]]
                else:
                    func = func + ints_id[offer_values[1]]
        solver.Add(func >= 1)

    status = solver.Solve()

    solution_ids = []

    if status == pywraplp.Solver.OPTIMAL:
        for var_int in ints:
            if var_int.solution_value() == 1:
                solution_ids.append(var_int.name())
    else:
        print("Not working")
        print(status)


    return sorted_packages, available_games, solution_ids, games_per_package, filtered_games


def get_packages():
    return packages


games = pd.read_csv("csv/bc_game.csv")
teams = pd.concat([games["team_home"], games["team_away"]])
teams = teams.unique()
offers = pd.read_csv("csv/bc_streaming_offer.csv")
packages = pd.read_csv("csv/bc_streaming_package.csv")
packages.set_index("id", inplace=True, drop=False)
packages_1c = packages.copy(True)
# Make the price of free packages 1c so the solver minimises the amount of packages
packages_1c["monthly_price_yearly_subscription_in_cents"] = (
    packages_1c["monthly_price_yearly_subscription_in_cents"].apply(lambda a: max(1, a)))
# Make the missing monthly prices like you would buy the yearly and only use it one month
for values in packages_1c.values:
    if math.isnan(values[2]):
        packages_1c.at[values[0], "monthly_price_cents"] = values[3] * 12

packages_1c["monthly_price_cents"] = (packages_1c["monthly_price_cents"].apply(lambda a: max(1, a)))
pass
