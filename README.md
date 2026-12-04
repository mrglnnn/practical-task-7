# Practical Task 7 — Batch Prediction Pipeline

A scheduled ML batch inference system using Python, SQLite and Random Forest.

## Objective
Read input features from a database, load a trained model, generate predictions in a batch, write the results to the database, and repeat automatically every five minutes.

## Architecture

```mermaid
flowchart TD
    A[Python Scheduler: every 5 minutes] --> B[Read SQLite input_data]
    B --> C[Load trained Random Forest model]
    C --> D[Predict Iris species in a batch]
    D --> E[Write predictions and UTC timestamp to SQLite]
```

## Setup (Python 3.11+; Python 3.12 recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python setup_project.py
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.
The setup trains a Random Forest with 100 trees on 120 Iris examples and stores the remaining 30 examples in SQLite for batch inference. The model and database are generated locally and are intentionally excluded from Git. Re-running setup does not erase prediction history.

## Run one batch

```bash
python batch_predict.py
python view_predictions.py
```

## Run automatically

```bash
python scheduler.py
```

The first batch runs immediately; subsequent batches start every 300 seconds. Keep the terminal and computer running. Stop with Ctrl+C. The scheduler does not overlap jobs and logs errors. It does not require internet access after installation.

To demonstrate scheduling without waiting five minutes:

```bash
python scheduler.py --interval-seconds 5 --runs 2
python view_predictions.py
```

## Database schema

| Table | Columns |
|---|---|
| `input_data` | `id`, `sepal_length`, `sepal_width`, `petal_length`, `petal_width` |
| `predictions` | `id`, `input_id`, `prediction`, `prediction_timestamp` |

Each prediction contains the species name (setosa, versicolor or virginica), the original input ID, and a UTC timestamp. Each batch reads all input rows and appends new results intentionally, preserving the history of scheduled runs. The script writes the complete batch in one database transaction.

## Tests

```bash
python -m unittest -v
```

Tests verify the end-to-end pipeline, repeated scheduling, prediction labels, timestamps, database integrity, empty input and missing artifacts. The tests use temporary databases and do not change your demonstration database.

## Project files

- `config.py`: shared paths and input feature names.
- `setup_project.py`: model training and database initialization.
- `batch_predict.py`: batch inference and storage.
- `scheduler.py`: periodic execution.
- `view_predictions.py`: inspect stored predictions.
- `test_pipeline.py`: automated tests.
- `requirements.txt`: Python dependencies.
