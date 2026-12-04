"""Display database counts and the ten most recent predictions."""
import sqlite3
from contextlib import closing
from config import DB_PATH

if __name__ == '__main__':
    if not DB_PATH.is_file():
        raise SystemExit('Run python setup_project.py first.')
    with closing(sqlite3.connect(DB_PATH)) as conn:
        for table in ('input_data', 'predictions'):
            count = conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
            print(f'{table}: {count} rows')
        print('\nID | Input ID | Prediction | UTC Timestamp')
        for row in conn.execute('''
            SELECT id, input_id, prediction, prediction_timestamp
            FROM predictions ORDER BY id DESC LIMIT 10
        '''):
            print(' | '.join(map(str, row)))
