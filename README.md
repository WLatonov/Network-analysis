# Gallica Network Analysis

Отдельный воспроизводимый проект для сетевого анализа корпуса французских газет Gallica за 1812–1825 гг. Проект соответствует расчётам статьи о сетевой структуре газетных упоминаний Александра I и Священного союза.

Репозиторий содержит код и конфигурацию, но не содержит OCR-корпус и изображения газет.

## Что входит в проект

- `scripts/analyze_network.py` — чтение корпуса, дедупликация страниц, выделение 100-словных окон, построение общей и периодических сетей, расчёт центральностей и событийно-акторной матрицы;
- `scripts/generate_figures.py` — рисунки 1, 2, 3а, 3б, 4, 6а и 6б;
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

Для рисунков 1, 2 и 4 по умолчанию показываются рёбра веса не менее 100. Порог можно изменить:

```bash
python scripts/generate_figures.py \
  --input results \
  --output results/figures \
  --edge-threshold 100
```

### Правила рисунков

- **Рисунок 2:** все узлы, являющиеся концами рёбер веса ≥ 100; площадь узла задаётся взвешенной степенью в показанной сети.
- **Рисунок 4:** Александр I, Священный союз и до пяти сильнейших соседей каждого из них; размеры двух центральных узлов фиксированы.
- **Рисунок 6а:** все десять событий, все 35 акторов и все ненулевые событийно-акторные связи.
- **Рисунок 6б:** для каждого события независимо сохраняется не более пяти связей с наибольшим числом совместных окон.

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
| `01_nodes.csv` | метрики узлов общей сети |
| `02_edges.csv` | рёбра и их веса |
| `03_windows.csv` | окна, акторы, события, даты и газеты |
| `04_network.graphml` | общая сеть для Gephi/Cytoscape |
| `network_*.graphml` | шесть периодических сетей |
| `09_period_node_metrics.csv` | центральности узлов по периодам |
| `10_period_edges.csv` | веса рёбер по периодам |
| `12_event_actor_matrix.csv` | двудольная событийно-акторная матрица |
| `16_alexander_alliance.csv` | совместные окна и две направленные доли |
| `figures/figure_4_neighbours.csv` | числа, по которым выбраны соседи рисунка 4 |
| `figures/figure_6b_core_edges.csv` | 48 связей читаемого ядра рисунка 6б |

## Определение веса ребра

Для акторов `i` и `j`:

```text
w(i,j) = число 100-словных окон, содержащих индикаторы i и j.
```

Повтор одного индикатора внутри окна учитывается один раз. Величина ребра обозначает совместную встречаемость в газетном тексте.

