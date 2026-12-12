# Gallica Network Analysis

## Что входит в проект

- `scripts/analyze_network.py` — чтение корпуса, дедупликация страниц, выделение 100-словных окон, построение общей и периодических сетей, расчёт центральностей и событийно-акторной матрицы;
- `scripts/generate_figures.py` — пять изображений, включённых в статью: рисунки 1, 2, 3, 4(а) и 4(б);
- `scripts/validate_results.py` — автоматическая проверка структуры и арифметики результатов;
- `src/gallica_network/definitions.py` — 35 акторов, десять событий, французские индикаторы и OCR-варианты;
- `config/newspapers.csv` — список 71 газеты, включённых в анализ;
- `docs/methodology.md` — формулы и правила построения сетей.

## Требования

- Python 3.10 или новее;
- пакеты из `requirements.txt`.

Установка:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Linux/macOS:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Формат корпуса

Скрипт рекурсивно ищет файлы `*_ocr_clean.txt`. Рядом с каждым текстом ожидается файл `*_metadata.json`.

Минимальный пример метаданных:

```json
{
  "periodical_title": "La Quotidienne",
  "issue_date": "1821-03-15"
}
```

Название должно совпадать с одной из строк `config/newspapers.csv`. Дата должна иметь формат `YYYY-MM-DD`.

Можно передать несколько корневых папок корпуса. Полностью совпадающие нормализованные тексты страниц учитываются один раз, поэтому дубликаты между корнями не удваивают результаты.

## Запуск анализа

Один корень корпуса:

```bash
python scripts/analyze_network.py \
  --corpus /path/to/corpus \
  --newspapers config/newspapers.csv \
  --output results
```

Несколько корней:

```bash
python scripts/analyze_network.py \
  --corpus /path/to/main_corpus \
  --corpus /path/to/additional_corpus \
  --newspapers config/newspapers.csv \
  --output results
```

В PowerShell перенос строки выполняется обратным апострофом:

```powershell
python scripts/analyze_network.py `
  --corpus "C:\path\to\main_corpus" `
  --corpus "C:\path\to\additional_corpus" `
  --newspapers "config\newspapers.csv" `
  --output "results"
```

Параметры, использованные в статье, установлены по умолчанию:

```text
--window 100
--step 100
--minimum-window 30
--year-from 1812
--year-to 1825
```

Окна неперекрывающиеся, поскольку `step = window = 100`.

## Создание рисунков

```bash
python scripts/generate_figures.py --input results --output results/figures
```

Для рисунков 1 и 2 по умолчанию показываются рёбра веса не менее 100. Порог можно изменить:

```bash
python scripts/generate_figures.py \
  --input results \
  --output results/figures \
  --edge-threshold 100
```

## Проверка результатов

```bash
python scripts/validate_results.py --input results
```

Проверяются наличие файлов, состав словарей, веса и расстояния рёбер, порядок периодов и обе формулы направленных долей Александра I и Священного союза.

Быстрая сквозная проверка на небольшом встроенном примере:

```bash
python tests/run_smoke_test.py
```

## Основные выходные файлы

| Файл | Содержание |
|---|---|
| `manifest.json` | параметры запуска и размеры обработанного корпуса |
| `table_3_actor_metrics.csv` | показатели Александра I, Священного союза и Меттерниха из таблицы 3 статьи |
| `network_*.graphml` | шесть периодических сетей, используемых в рисунках 1 и 2 |
| `period_node_metrics.csv` | центральности узлов по периодам, используемые в интерпретации рисунков 1 и 2 |
| `event_actor_matrix.csv` | двудольная событийно-акторная матрица для рисунков 4(а) и 4(б) |
| `alexander_alliance_shares.csv` | совместные окна и две направленные доли для рисунка 3 |
| `actor_dictionary.csv` | словарь 35 акторов, соответствующий таблице 1 статьи |
| `event_dictionary.csv` | десять событийных кодов, соответствующих таблице 2 статьи |
| `figures/figure_1_period_networks.png` | рисунок 1 статьи |
| `figures/figure_2_ego_networks.png` | рисунок 2 статьи |
| `figures/figure_3_conditional_shares.png` | рисунок 3 статьи |
| `figures/figure_4a_full_bipartite.png` | рисунок 4(а) статьи: все десять событий и 35 акторов |
| `figures/figure_4b_readable_core.png` | рисунок 4(б) статьи: не более пяти сильнейших связей для каждого события |

## Определение веса ребра

Для акторов `i` и `j`:

```text
w(i,j) = число 100-словных окон, содержащих индикаторы i и j.
```

Повтор одного индикатора внутри окна учитывается один раз. Величина ребра обозначает совместную встречаемость в газетном тексте.

