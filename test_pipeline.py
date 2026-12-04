import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from batch_predict import run_batch
from scheduler import schedule
from setup_project import setup


class PipelineTests(unittest.TestCase):
    def test_end_to_end_and_scheduling(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / 'test.db'
            model = Path(directory) / 'model.joblib'
            count, accuracy = setup(db, model)
            self.assertEqual(count, 30)
            self.assertGreater(accuracy, 0.8)
            self.assertEqual(run_batch(db, model), 30)
            schedule(interval=0.05, runs=2, job=lambda: run_batch(db, model))
            with closing(sqlite3.connect(db)) as conn:
                self.assertEqual(conn.execute('SELECT COUNT(*) FROM predictions').fetchone()[0], 90)
                self.assertEqual(conn.execute('SELECT COUNT(DISTINCT prediction_timestamp) FROM predictions').fetchone()[0], 3)
                self.assertEqual(conn.execute('SELECT COUNT(DISTINCT input_id) FROM predictions').fetchone()[0], 30)
                labels = {row[0] for row in conn.execute('SELECT DISTINCT prediction FROM predictions')}
                self.assertEqual(labels, {'setosa', 'versicolor', 'virginica'})
                self.assertEqual(conn.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_missing_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):
                run_batch(Path(directory) / 'missing.db', Path(directory) / 'missing.joblib')

    def test_empty_input(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / 'test.db'
            model = Path(directory) / 'model.joblib'
            setup(db, model)
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute('DELETE FROM input_data')
            self.assertEqual(run_batch(db, model), 0)


if __name__ == '__main__':
    unittest.main()
