# Проект ОКН: английская Премьер-лига

## Тема и исследовательский вопрос

Анализ результатов матчей английской Премьер-лиги. Исследовательский вопрос: какие команды набирают больше очков и забивают больше голов, как меняется результативность по времени и связаны ли голы хозяев и гостей?

## Данные

Используется открытый CSV с результатами матчей АПЛ из [репозитория premier-league-data](https://github.com/AnishKhetani/premier-league-data). Первичный источник данных указан в репозитории: [football-data.co.uk](https://www.football-data.co.uk/). Файл находится в `data/source.csv`.

## Запуск

Требуется Python 3. Сначала создайте виртуальное окружение и установите зависимости:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/analysis.py
```

Скрипт определяет путь к CSV относительно собственного файла, поэтому его можно запускать из другой текущей папки.

## Структура

- `src/load_data.py` — чтение CSV;
- `src/analysis.py` — запуск анализа;
- `results/answers.txt` — результаты расчётов;
- `charts/` — `goals_by_year.png`, `top_teams_goals.png`, `home_goals_histogram.png` и `home_vs_away_scatter.png`;
- `dashboard/` — ссылка и скриншот дашборда Yandex DataLens;
- `report.md` — выводы и ограничение данных.

Программа читает CSV и рассчитывает среднее число голов хозяев, команды с наибольшим числом голов и очков, голы по месяцам, сравнение результативности дома и в гостях, а также средний тотал матча. Блок NumPy записывается в `results/answers.txt`, а четыре графика — в `charts/`. Инструкция по DataLens находится в `dashboard/SETUP.md`; сам дашборд будет добавлен отдельно.

## План истории Git

Планируемые коммиты — каждый после появления соответствующего реального результата:

1. `scaffold EPL project structure` — папки и стартовые файлы.
2. `add selected Premier League CSV` — исходные данные и ссылка на источник.
3. `read CSV from project-relative path` — загрузчик и проверка запуска из другой папки.
4. `validate match fields and missing values` — проверка заголовков и пропусков.
5. `calculate points for match outcomes` — показатель 3/1/0.
6. `aggregate team match statistics` — сравнение команд.
7. `summarize goals by month and season` — группировка по времени.
8. `add NumPy summaries for match statistics` — массивы и срезы.
9. `plot goal trend over time` — линейный график.
10. `plot team totals and goal distributions` — столбцы, гистограмма и scatter.
11. `add DataLens dashboard link and screenshot` — фактические материалы дашборда.
12. `write findings and finish project documentation` — выводы, ограничение данных и итоговый README.
