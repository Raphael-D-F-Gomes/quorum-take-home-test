# Legislative Data Insights

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -e .
```

## Commands

```bash
# Legislator summary (with validation)
python -m src.legislative_data_insights.main legislator-summary

# Bill summary (with validation)
python -m src.legislative_data_insights.main bill-summary

# Skip validation for faster iteration
python -m src.legislative_data_insights.main --skip-validate legislator-summary
python -m src.legislative_data_insights.main --skip-validate bill-summary
```

Outputs are written to `data/output/`.

## Tests

```bash
pytest
```

## Data

- `data/input/`: source CSVs consumed by the readers.
- `data/output/`: generated validation reports and summaries.
- `tests/data/`: fixture CSVs used by automated tests.

## Project Structure

- `src/legislative_data_insights/etl/`: readers and writers.
- `src/legislative_data_insights/validation/`: validation logic.
- `src/legislative_data_insights/data_analysis/`: insight generation.
- `tests/`: unit tests with reusable fixtures.

