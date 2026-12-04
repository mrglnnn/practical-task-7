"""Train a model and populate the SQLite input table with held-out examples."""
import sqlite3
from contextlib import closing

import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

from config import DB_PATH, MODEL_PATH


def setup(db_path=DB_PATH, model_path=MODEL_PATH):
    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2, random_state=42,
        stratify=iris.target,
    )
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    accuracy = accuracy_score(y_test, model.predict(X_test))
    joblib.dump({'model': model, 'target_names': iris.target_names.tolist()}, model_path)

    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute('PRAGMA foreign_keys = ON')
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS input_data (
                id INTEGER PRIMARY KEY,
                sepal_length REAL NOT NULL,
                sepal_width REAL NOT NULL,
                petal_length REAL NOT NULL,
                petal_width REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                input_id INTEGER NOT NULL REFERENCES input_data(id),
                prediction TEXT NOT NULL,
                prediction_timestamp TEXT NOT NULL
            );
        ''')
        conn.executemany('''
            INSERT OR IGNORE INTO input_data
            (id, sepal_length, sepal_width, petal_length, petal_width)
            VALUES (?, ?, ?, ?, ?)
        ''', [(i, *map(float, row)) for i, row in enumerate(X_test, start=1)])
        count = conn.execute('SELECT COUNT(*) FROM input_data').fetchone()[0]
    print(f'Training rows: {len(X_train)}; held-out accuracy: {accuracy:.2%}')
    print(f'Input rows in SQLite: {count}')
    print(f'Model saved: {model_path}')
    return count, accuracy


if __name__ == '__main__':
    setup()
