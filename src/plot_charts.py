"""Create the four required Matplotlib charts from the match CSV rows."""

from datetime import datetime
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np


CHART_DIRECTORY = Path(__file__).resolve().parents[1] / "charts"


def parse_number(value):
    """Return a finite number from a CSV cell, or None for invalid text."""
    if value is None or value.strip() == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def yearly_average_goals(matches):
    """Calculate average total goals per match for each calendar year."""
    goals_by_year = {}
    matches_by_year = {}

    for match in matches:
        try:
            year = datetime.strptime(match.get("date", ""), "%Y-%m-%d").year
        except (TypeError, ValueError):
            continue

        home_goals = parse_number(match.get("fthg", ""))
        away_goals = parse_number(match.get("ftag", ""))
        if home_goals is None or away_goals is None:
            continue

        goals_by_year[year] = goals_by_year.get(year, 0) + home_goals + away_goals
        matches_by_year[year] = matches_by_year.get(year, 0) + 1

    years = sorted(goals_by_year)
    averages = [goals_by_year[year] / matches_by_year[year] for year in years]
    return years, averages


def team_goal_totals(matches):
    """Sum goals for each club, using home and away records in the CSV."""
    goals_by_team = {}
    for match in matches:
        sides = (
            (match.get("home_team", ""), match.get("fthg", "")),
            (match.get("away_team", ""), match.get("ftag", "")),
        )
        for team_name, score_text in sides:
            score = parse_number(score_text)
            if team_name and score is not None:
                goals_by_team[team_name] = goals_by_team.get(team_name, 0) + score
    return goals_by_team


def valid_numeric_column(matches, column_name):
    """Return all valid numbers from the selected CSV column."""
    numbers = []
    for match in matches:
        number = parse_number(match.get(column_name, ""))
        if number is not None:
            numbers.append(number)
    return np.array(numbers, dtype=float)


def plot_yearly_average_goals(matches):
    """Save a line chart showing the average match total by calendar year."""
    years, averages = yearly_average_goals(matches)
    if not years:
        raise ValueError("Нет подходящих чисел для линейного графика.")

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(years, averages, color="#176B87", marker="o", linewidth=2, markersize=4)
    ax.set_title("Среднее число голов за матч по годам")
    ax.set_xlabel("Год")
    ax.set_ylabel("Голов за матч")
    ax.set_xticks(years[::3])
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHART_DIRECTORY / "goals_by_year.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_top_team_goals(matches):
    """Save a bar chart for the ten teams with the most goals in the CSV."""
    goals_by_team = team_goal_totals(matches)
    top_teams = sorted(goals_by_team.items(), key=lambda item: item[1], reverse=True)[:10]
    if not top_teams:
        raise ValueError("Нет подходящих чисел для столбчатого графика.")

    team_names = [team for team, _ in top_teams]
    goals = [total for _, total in top_teams]
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.bar(team_names, goals, color="#4C956C")
    ax.set_title("10 команд с наибольшим суммарным числом голов")
    ax.set_xlabel("Команда")
    ax.set_ylabel("Забитые голы")
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.tick_params(axis="x", labelrotation=35)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHART_DIRECTORY / "top_teams_goals.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_home_goals_histogram(matches):
    """Save a histogram for the home full-time goal count (fthg)."""
    values = valid_numeric_column(matches, "fthg")
    if not values.size:
        raise ValueError("Нет подходящих чисел для гистограммы.")

    bin_edges = np.arange(int(values.min()), int(values.max()) + 2) - 0.5
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.hist(values, bins=bin_edges, color="#F4A261", edgecolor="#333333")
    ax.set_title("Распределение голов хозяев за матч")
    ax.set_xlabel("Голы хозяев (fthg)")
    ax.set_ylabel("Количество матчей")
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHART_DIRECTORY / "home_goals_histogram.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_home_away_scatter(matches):
    """Save a scatter plot comparing home and away full-time goals."""
    home_goals = []
    away_goals = []
    for match in matches:
        home_score = parse_number(match.get("fthg", ""))
        away_score = parse_number(match.get("ftag", ""))
        if home_score is not None and away_score is not None:
            home_goals.append(home_score)
            away_goals.append(away_score)

    if not home_goals:
        raise ValueError("Нет подходящих пар чисел для scatter-графика.")

    fig, ax = plt.subplots(figsize=(8, 7))
    ax.scatter(home_goals, away_goals, s=16, alpha=0.18, color="#6A4C93")
    ax.set_title("Голы хозяев и гостей в одном матче")
    ax.set_xlabel("Голы хозяев (fthg)")
    ax.set_ylabel("Голы гостей (ftag)")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(CHART_DIRECTORY / "home_vs_away_scatter.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_all_charts(matches):
    """Create and save each required chart in the project's charts folder."""
    CHART_DIRECTORY.mkdir(parents=True, exist_ok=True)
    plot_yearly_average_goals(matches)
    plot_top_team_goals(matches)
    plot_home_goals_histogram(matches)
    plot_home_away_scatter(matches)
