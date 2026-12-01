"""Validated research predictions and a JSON command-line demo.

Run `python -m src.prediction --prepare-model` before predicting.
Only load model bundles from trusted sources: joblib loading executes code.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline

from src.preprocessing import (CATEGORICAL, DATA_PATH, NUMERIC, PROJECT_ROOT,
                               build_preprocessor, load_dataset, split_dataset)
from src.training import baseline_models

FEATURES = NUMERIC + CATEGORICAL
DEFAULT_DIR = PROJECT_ROOT / 'artifacts' / 'prediction'
NOTICE = 'Research prediction of the dataset label; not a diagnosis. Model scores are not calibrated clinical probabilities.'


def prepare_model(output_dir=DEFAULT_DIR):
    """Refit the Milestone 3 winner in this environment; never score the test set."""
    X, _, y, _ = split_dataset(load_dataset())
    pipeline = Pipeline([('preprocessor', build_preprocessor()),
                         ('model', baseline_models()['Random forest (balanced)'])]).fit(X, y)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    metadata = {'model': 'Milestone 3 balanced random forest (compatible refit)',
                'sklearn_version': sklearn.__version__, 'numpy_version': np.__version__,
                'features': FEATURES, 'train_records': len(X), 'random_state': 42,
                'test_evaluated': False, 'include_health': False,
                'dataset_sha256': hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()}
    joblib.dump(pipeline, output_dir / 'pipeline.joblib')
    (output_dir / 'metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    return output_dir


def validate_record(record):
    """Require all fields; explicit null/blank values use training imputation."""
    if not isinstance(record, dict):
        raise ValueError('Input must be one JSON object containing student feature fields.')
    missing = sorted(set(FEATURES) - set(record))
    extra = sorted(set(record) - set(FEATURES))
    if missing or extra:
        raise ValueError(f'Incorrect fields. Missing: {missing}; unexpected: {extra}.')
    cleaned, notices = {}, []
    for key in FEATURES:
        value = record[key]
        if value is None or (isinstance(value, str) and not value.strip()):
            cleaned[key] = np.nan
            notices.append(f'{key}: missing value; using training-data imputation.')
            continue
        if key in NUMERIC:
            if isinstance(value, bool) or not isinstance(value, (int, float, str)):
                raise ValueError(f'{key} must be a finite number or null.')
            try:
                number = float(value)
            except ValueError as error:
                raise ValueError(f'{key} must be a finite number or null.') from error
            if not math.isfinite(number):
                raise ValueError(f'{key} must be finite.')
            if key in ['Age', 'Current_semester'] and not number.is_integer():
                raise ValueError(f'{key} must be an integer.')
            if number < 0 or (key == 'Age' and number == 0):
                raise ValueError(f'{key} has an invalid negative or zero value.')
            if key == 'CGPA' and number > 4:
                raise ValueError('CGPA must be between 0 and 4 on the dataset scale.')
            cleaned[key] = number
        else:
            if not isinstance(value, str):
                raise ValueError(f'{key} must be text or null.')
            cleaned[key] = value.strip()
    if all(pd.isna(v) for v in cleaned.values()):
        raise ValueError('Provide at least one non-missing feature value.')
    return pd.DataFrame([cleaned], columns=FEATURES), notices


class Predictor:
    def __init__(self, artifact_dir=DEFAULT_DIR):
        artifact_dir = Path(artifact_dir)
        if not (artifact_dir / 'metadata.json').exists() or not (artifact_dir / 'pipeline.joblib').exists():
            raise FileNotFoundError('Prediction bundle not found. Run: python -m src.prediction --prepare-model')
        self.metadata = json.loads((artifact_dir / 'metadata.json').read_text(encoding='utf-8'))
        if self.metadata['sklearn_version'] != sklearn.__version__ or self.metadata['numpy_version'] != np.__version__:
            raise ValueError('Model package versions differ. Rebuild with: python -m src.prediction --prepare-model')
        self.pipeline = joblib.load(artifact_dir / 'pipeline.joblib')

    def predict(self, record):
        frame, notices = validate_record(record)
        encoder = self.pipeline.named_steps['preprocessor'].named_transformers_['categorical'].named_steps['encoder']
        for name, categories in zip(CATEGORICAL, encoder.categories_):
            value = frame.iloc[0][name]
            if not pd.isna(value) and value not in categories:
                notices.append(f'{name}: unseen category; this feature is encoded as all zeros.')
        # These are observed coverage ranges, not validity or clinical boundaries.
        for name, low, high in [('Age', 17, 28), ('Current_semester', 0, 13),
                                ('CGPA', 2.25, 4), ('Cost_without_study', 0, 32000)]:
            value = frame.iloc[0][name]
            if not pd.isna(value) and not low <= value <= high:
                notices.append(f'{name}: outside observed dataset range {low} to {high}; reliability is unknown.')
        label = int(self.pipeline.predict(frame)[0])
        positive_index = list(self.pipeline.classes_).index(1)
        score = float(self.pipeline.predict_proba(frame)[0, positive_index])
        return {'predicted_dataset_label': 'Yes' if label else 'No',
                'model_score_yes': score, 'model': self.metadata['model'],
                'warnings': notices, 'notice': NOTICE}


def main(argv=None):
    parser = argparse.ArgumentParser(description='Student depression dataset prediction demo')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--prepare-model', action='store_true', help='Refit the selected baseline on training rows')
    group.add_argument('--input', type=Path, help='Path to one JSON student feature record')
    parser.add_argument('--model-dir', type=Path, default=DEFAULT_DIR)
    args = parser.parse_args(argv)
    try:
        if args.prepare_model:
            print(f'Prepared training-only baseline bundle: {prepare_model(args.model_dir)}')
        else:
            record = json.loads(args.input.read_text(encoding='utf-8'))
            print(json.dumps(Predictor(args.model_dir).predict(record), indent=2, allow_nan=False))
    except (ValueError, FileNotFoundError, OSError) as error:
        parser.exit(2, f'Error: {error}\n')


if __name__ == '__main__':
    main()
