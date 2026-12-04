"""Run the batch immediately, then every 300 seconds by default."""
import argparse
import logging
import math
import time

from batch_predict import run_batch
from config import DB_PATH, MODEL_PATH


def schedule(interval=300, runs=None, job=run_batch):
    if not math.isfinite(interval) or interval <= 0 or (runs is not None and runs < 1):
        raise ValueError('Interval and run count must be positive.')
    completed = 0
    while runs is None or completed < runs:
        started = time.monotonic()
        try:
            job()
        except Exception:
            logging.exception('Batch failed')
            if runs is not None:
                raise
        completed += 1
        if runs is None or completed < runs:
            time.sleep(max(0, interval - (time.monotonic() - started)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--interval-seconds', type=float, default=300)
    parser.add_argument('--runs', type=int, default=None, help='Stop after N runs (for testing).')
    args = parser.parse_args()
    if not DB_PATH.is_file() or not MODEL_PATH.is_file():
        parser.error('Run python setup_project.py first.')
    if not math.isfinite(args.interval_seconds) or args.interval_seconds <= 0 or (args.runs is not None and args.runs < 1):
        parser.error('Interval and run count must be positive.')
    print(f'Scheduler started: every {args.interval_seconds:g} seconds.', flush=True)
    try:
        schedule(args.interval_seconds, args.runs)
    except KeyboardInterrupt:
        print('\nScheduler stopped.')
