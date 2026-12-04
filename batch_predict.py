"""Run one batch: SQLite -> trained model -> SQLite."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

import joblib

from config import DB_PATH, MODEL_PATH, FEATURES


def run_batch(db_path=DB_PATH, model_path=MODEL_PATH):
    if not db_path.is_file() or not model_path.is_file():
        raise FileNotFoundError('Run python setup_project.py first.')
    bundle = joblib.load(model_path)  # Only load the locally generated model.
    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute('PRAGMA foreign_keys = ON')
        rows = conn.execute(
            'SELECT id, ' + ', '.join(FEATURES) + ' FROM input_data ORDER BY id'
        ).fetchall()
        if not rows:
            print('No input rows found.', flush=True)
            return 0
        classes = bundle['model'].predict([row[1:] for row in rows])
        timestamp = datetime.now(timezone.utc).isoformat(timespec='microseconds')
        records = [(row[0], bundle['target_names'][int(label)], timestamp)
                   for row, label in zip(rows, classes)]
        conn.executemany('''
            INSERT INTO predictions (input_id, prediction, prediction_timestamp)
            VALUES (?, ?, ?)
        ''', records)
    print(f'[{timestamp}] Saved {len(records)} predictions.', flush=True)
    return len(records)


if __name__ == '__main__':
    run_batch()
