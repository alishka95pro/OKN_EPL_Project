"""Calculate simple statistics from English Premier League match results."""

from datetime import datetime
import math
from pathlib import Path

import numpy as np

from load_data import CSV_FILE, DataLoadError, load_matches
from plot_charts import save_all_charts


REQUIRED_COLUMNS = ("date", "home_team", "away_team", "fthg", "ftag", "ftr")
ANSWERS_FILE = Path(__file__).resolve().parents[1] / "results" / "answers.txt"


def check_required_columns(matches):
    """Stop early if the CSV does not contain the fields used in the analysis."""
    if not matches:
        raise ValueError("В CSV нет строк с матчами.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in matches[0]
    ]
    if missing_columns:
        names = ", ".join(missing_columns)
        raise ValueError(f"В CSV не найдены нужные столбцы: {names}")


def parse_number(value):
    """Convert a CSV value to a finite number, or return None if it is invalid."""
    if value is None or value.strip() == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def average(numbers):
    """Return the mean of a non-empty list of numbers."""
    if not numbers:
        return None
    return sum(numbers) / len(numbers)


def get_valid_numbers(matches, column_name):
    """Collect valid numeric values from one column and count skipped values."""
    numbers = []
    skipped = 0
    for match in matches:
        number = parse_number(match.get(column_name, ""))
        if number is None:
            skipped += 1
        else:
            numbers.append(number)
    return numbers, skipped


def calculate_team_goals(matches):
    """Add home and away goals to the total for the team that scored them."""
    goals_by_team = {}
    skipped_values = 0

    for match in matches:
        sides = (
            (match.get("home_team", ""), match.get("fthg", "")),
            (match.get("away_team", ""), match.get("ftag", "")),
        )
        for team_name, score_text in sides:
            score = parse_number(score_text)
            if not team_name or score is None:
                skipped_values += 1
                continue
            goals_by_team[team_name] = goals_by_team.get(team_name, 0) + score

    return goals_by_team, skipped_values


def calculate_team_points(matches):
    """Award three points for a win and one point to each team for a draw."""
    points_by_team = {}
    skipped_matches = 0

    for match in matches:
        home_team = match.get("home_team", "")
        away_team = match.get("away_team", "")
        result = match.get("ftr", "").upper()
        if not home_team or not away_team or result not in ("H", "D", "A"):
            skipped_matches += 1
            continue

        points_by_team.setdefault(home_team, 0)
        points_by_team.setdefault(away_team, 0)
        if result == "H":
            points_by_team[home_team] += 3
        elif result == "A":
            points_by_team[away_team] += 3
        else:
            points_by_team[home_team] += 1
            points_by_team[away_team] += 1

    return points_by_team, skipped_matches


def calculate_monthly_goals(matches):
    """Sum full-time goals for each calendar month in the CSV."""
    goals_by_month = {}
    skipped_matches = 0

    for match in matches:
        date_text = match.get("date", "")
        home_goals = parse_number(match.get("fthg", ""))
        away_goals = parse_number(match.get("ftag", ""))
        try:
            match_date = datetime.strptime(date_text, "%Y-%m-%d")
        except (TypeError, ValueError):
            skipped_matches += 1
            continue

        if home_goals is None or away_goals is None:
            skipped_matches += 1
            continue

        month = match_date.strftime("%Y-%m")
        goals_by_month[month] = goals_by_month.get(month, 0) + home_goals + away_goals

    return goals_by_month, skipped_matches


def compare_home_and_away_goals(matches):
    """Compare average goals scored by home and away teams per match."""
    home_goals, skipped_home = get_valid_numbers(matches, "fthg")
    away_goals, skipped_away = get_valid_numbers(matches, "ftag")
    return average(home_goals), average(away_goals), skipped_home + skipped_away


def calculate_average_match_goals(matches):
    """Calculate the average match total using home goals plus away goals."""
    match_totals = []
    skipped_matches = 0

    for match in matches:
        home_goals = parse_number(match.get("fthg", ""))
        away_goals = parse_number(match.get("ftag", ""))
        if home_goals is None or away_goals is None:
            skipped_matches += 1
            continue
        match_totals.append(home_goals + away_goals)

    return average(match_totals), skipped_matches


def build_numpy_answers(matches):
    """Build NumPy arrays only from valid numeric values in the CSV rows."""
    home_goals = []
    home_away_pairs = []

    for match in matches:
        home_score = parse_number(match.get("fthg", ""))
        away_score = parse_number(match.get("ftag", ""))
        if home_score is not None:
            home_goals.append(home_score)
        if home_score is not None and away_score is not None:
            home_away_pairs.append([home_score, away_score])

    values = np.array(home_goals, dtype=float)
    table = np.array(home_away_pairs, dtype=float).reshape((-1, 2))
    lines = ["Одномерный NumPy-массив: голы хозяев (fthg)"]
    lines.append(f"shape: {values.shape}")

    if values.size:
        mean_value = values.mean()
        maximum_value = values.max()
        above_average = values[values > mean_value]
        lines.append(f"mean: {mean_value:.2f}")
        lines.append(f"max: {maximum_value:.2f}")
        lines.append(f"Значений выше среднего: {len(above_average)}")
    else:
        lines.append("mean и max: нет числовых значений")
        lines.append("Значений выше среднего: 0")

    lines.append("Двумерный NumPy-массив: fthg и ftag")
    lines.append(f"shape: {table.shape}")
    lines.append("Срез первых трёх строк и двух столбцов:")
    lines.append(str(table[:3, :2]))
    return lines


def format_number(number):
    """Show a number with two digits after the decimal point."""
    if number is None:
        return "нет данных"
    return f"{number:.2f}"


def build_answers(matches):
    """Run each calculation and return the lines for the console and text file."""
    check_required_columns(matches)
    lines = [
        f"Строк прочитано из CSV: {len(matches)}",
    ]

    home_goals, skipped_home_goals = get_valid_numbers(matches, "fthg")
    lines.append(
        "Среднее число голов хозяев за матч (fthg): "
        f"{format_number(average(home_goals))}"
    )

    goals_by_team, skipped_team_values = calculate_team_goals(matches)
    if goals_by_team:
        top_team = max(goals_by_team, key=goals_by_team.get)
        lines.append(
            f"Команда с наибольшим суммарным числом голов: {top_team} "
            f"({goals_by_team[top_team]:.0f})"
        )
    else:
        lines.append("Команда с наибольшим суммарным числом голов: нет данных")

    points_by_team, skipped_points = calculate_team_points(matches)
    if points_by_team:
        top_points_team = max(points_by_team, key=points_by_team.get)
        lines.append(
            f"Команда с наибольшим суммарным числом очков: {top_points_team} "
            f"({points_by_team[top_points_team]})"
        )
    else:
        lines.append("Команда с наибольшим суммарным числом очков: нет данных")

    monthly_goals, skipped_months = calculate_monthly_goals(matches)
    lines.append("Сумма голов по месяцам (YYYY-MM):")
    if monthly_goals:
        for month in sorted(monthly_goals):
            lines.append(f"  {month}: {monthly_goals[month]:.0f}")
    else:
        lines.append("  нет данных")

    home_average, away_average, skipped_comparison = compare_home_and_away_goals(
        matches
    )
    lines.append(
        "Сравнение среднего числа голов: дома "
        f"{format_number(home_average)}, в гостях {format_number(away_average)}"
    )

    average_match_total, skipped_match_totals = calculate_average_match_goals(matches)
    lines.append(
        "Среднее число голов за матч, рассчитанное как fthg + ftag: "
        f"{format_number(average_match_total)}"
    )

    lines.append(
        "Пропущенные значения по вычислениям: "
        f"fthg для среднего — {skipped_home_goals}; "
        f"голы по командам — {skipped_team_values}; "
        f"очки по командам — {skipped_points}; "
        f"матчи по месяцам — {skipped_months}; "
        f"сравнение дома/в гостях — {skipped_comparison}; "
        f"тотал матча — {skipped_match_totals}"
    )
    return lines


def save_answers(lines, file_path=ANSWERS_FILE):
    """Write all result lines to the requested UTF-8 text file."""
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open("w", encoding="utf-8", newline="\n") as answers_file:
        answers_file.write("\n".join(lines) + "\n")


def main():
    """Load match data, print the calculations, and save the same results."""
    try:
        matches = load_matches(CSV_FILE)
        answers = build_answers(matches)
        answers.extend(["", "Блок NumPy:"])
        answers.extend(build_numpy_answers(matches))
        save_answers(answers)
    except (DataLoadError, ValueError) as error:
        message = f"Ошибка: {error}"
        print(message)
        save_answers([message])
        return

    print("\n".join(answers))
    print(f"\nРезультаты записаны в {ANSWERS_FILE}")
    try:
        save_all_charts(matches)
    except (OSError, ValueError) as error:
        print(f"Не удалось создать графики: {error}")
        return
    print(f"Созданы четыре графика в папке {Path(__file__).resolve().parents[1] / 'charts'}")


if __name__ == "__main__":
    main()
