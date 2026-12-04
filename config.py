from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / 'database.db'
MODEL_PATH = ROOT / 'model.joblib'
FEATURES = ('sepal_length', 'sepal_width', 'petal_length', 'petal_width')
