import math

import pandas as pd
from ortools.linear_solver import pywraplp


def get_teams():
    return teams


def sorted_streaming(wanted_teams, selected_interest, selected_pricing, buttons):
    selected_interest = selected_interest.lower()
    if selected_pricing == buttons["price"][1][0]:
        selected_pricing = "monthly_price_yearly_subscription_in_cents"
    else:
        selected_pricing = "monthly_price_cents"
    filtered_games = games[games["team_home"].isin(wanted_teams) | games["team_away"].isin(wanted_teams)]
    available_games = []
    for game in filtered_games["id"].unique():
        offers_per_game = offers[offers["game_id"] == game]
        if offers_per_game[selected_interest].sum() > 0:
            available_games.append(game)
    filtered_offers = offers[offers["game_id"].isin(available_games)]

    sorted_packages = filtered_offers[filtered_offers[selected_interest] == 1]["streaming_package_id"].value_counts()
    games_per_package = dict()
    for package in sorted_packages.index:
        games_package = filtered_offers[(filtered_offers[selected_interest] == 1) &
                                        (filtered_offers["streaming_package_id"] == package)]["game_id"]
        games_per_package[package] = games_package

    solver: pywraplp.Solver = pywraplp.Solver.CreateSolver("GLOP")
    if not solver:
        print("Could not create solver GLOP")
        return

    package_variables = dict()
    func = False
    for package_id in sorted_packages.index:
        package_variable = solver.IntVar(0, 1, str(package_id))  # Package can either be selected or not
        package_variables[package_id] = package_variable
        # Because the variable can only be 0 or 1, we can just multiply by it to select the price
        if not func:
            func = packages_1c.at[package_id, selected_pricing] * package_variable
        else:
            func = func + packages_1c.at[package_id, selected_pricing] * package_variable

    solver.Minimize(func)
    for game in available_games:
        offers_per_game = filtered_offers[filtered_offers["game_id"] == game]
        func = False
        for offer_values in offers_per_game.values:
            if selected_interest == "live":
                is_available = offer_values[2]
            else:
                is_available = offer_values[3]
            if is_available == 1:
                package_id = offer_values[1]
                if not func:
                    func = package_variables[package_id]
                else:
                    func = func + package_variables[package_id]
        # For each game there needs to be at least one package selected that contains it
        solver.Add(func >= 1)

    solver.Solve()

    solution_ids = []

    for package_variable in package_variables.values():
        if package_variable.solution_value() == 1:
            solution_ids.append(package_variable.name())

    return sorted_packages, available_games, solution_ids, games_per_package, filtered_games


games = pd.read_csv("csv/bc_game.csv")
teams = pd.concat([games["team_home"], games["team_away"]])
teams = teams.unique()
offers = pd.read_csv("csv/bc_streaming_offer.csv")
packages = pd.read_csv("csv/bc_streaming_package.csv")
packages.set_index("id", inplace=True, drop=False)
packages_1c = packages.copy(True)
# Make the price of free packages 1c so the solver minimizes the number of packages
packages_1c["monthly_price_yearly_subscription_in_cents"] = (
    packages_1c["monthly_price_yearly_subscription_in_cents"].apply(lambda a: max(1, a)))
# Make the missing monthly prices like you would buy the yearly and only use it one month
for values in packages_1c.values:
    if math.isnan(values[2]):
        packages_1c.at[values[0], "monthly_price_cents"] = values[3] * 12

packages_1c["monthly_price_cents"] = (packages_1c["monthly_price_cents"].apply(lambda a: max(1, a)))
pass
