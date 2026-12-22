"""Read and validate the project's CSV file."""

import csv
from pathlib import Path


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]
CSV_FILE = PROJECT_DIRECTORY / "data" / "source.csv"


class DataLoadError(Exception):
    """An error that explains why the CSV could not be loaded."""


def load_matches(file_path=CSV_FILE):
    """Return CSV rows as dictionaries with clean, lowercase column names."""
    file_path = Path(file_path)

    try:
        with file_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file, strict=True)
            if not reader.fieldnames:
                raise DataLoadError("В CSV нет строки с названиями столбцов.")

            column_names = [name.strip().lower() for name in reader.fieldnames]
            if any(not name for name in column_names):
                raise DataLoadError("В CSV есть пустое название столбца.")
            if len(column_names) != len(set(column_names)):
                raise DataLoadError("В CSV есть повторяющиеся названия столбцов.")

            reader.fieldnames = column_names
            matches = []
            for row in reader:
                if None in row:
                    raise DataLoadError(
                        f"В строке {reader.line_num} больше значений, чем столбцов."
                    )
                matches.append(
                    {
                        name: (value.strip() if value is not None else "")
                        for name, value in row.items()
                    }
                )
            return matches
    except DataLoadError:
        raise
    except FileNotFoundError as error:
        raise DataLoadError(f"Файл не найден: {file_path}") from error
    except PermissionError as error:
        raise DataLoadError(f"Нет доступа к файлу: {file_path}") from error
    except UnicodeDecodeError as error:
        raise DataLoadError("Не удалось прочитать CSV: проверь кодировку файла.") from error
    except (csv.Error, OSError) as error:
        raise DataLoadError(f"Ошибка чтения CSV: {error}") from error
