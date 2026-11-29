"""Reproducible preparation of the student depression research dataset."""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / 'Student Depression Detection Dataset' / 'Student_Depression_Dataset.csv'
TARGET = 'Depression'
NUMERIC = ['Age', 'Current_semester', 'CGPA', 'Cost_without_study']
CATEGORICAL = ['Gender', 'Family_background', 'Relationship_status', 'Marital_status',
               'Living_style', 'friend_circle', 'Home_division']


def load_dataset(path=DATA_PATH):
    """Validate schema and labels, trim text, and represent blanks as missing.

    No rows are dropped and no semester or cost values are silently corrected.
    Numeric parsing fails for unexpected text instead of discarding information.
    """
    frame = pd.read_csv(path)
    expected = set(NUMERIC + CATEGORICAL + ['Health_condition', TARGET])
    if set(frame.columns) != expected:
        raise ValueError(f'Unexpected dataset columns: {set(frame.columns) ^ expected}')
    for column in frame.select_dtypes(include=['object', 'string']).columns:
        frame[column] = frame[column].str.strip().replace('', np.nan)
    if frame.empty or frame[TARGET].isna().any() or not set(frame[TARGET].unique()) <= {'Yes', 'No'}:
        raise ValueError('Expected nonempty data with complete Yes/No target labels.')
    for column in NUMERIC:
        frame[column] = pd.to_numeric(frame[column], errors='raise')
        if np.isinf(frame[column].to_numpy(dtype=float)).any():
            raise ValueError(f'Infinite value in {column}')
    if frame.duplicated().any():
        raise ValueError('Exact duplicate rows require review before splitting.')
    return frame


def split_dataset(frame, *, include_health=False, test_size=0.2, random_state=42):
    """Return raw train/test features and binary labels with stable row indexes."""
    columns = NUMERIC + CATEGORICAL + (['Health_condition'] if include_health else [])
    X = frame.loc[:, columns].copy()
    y = frame[TARGET].map({'No': 0, 'Yes': 1}).astype('int64')
    return train_test_split(X, y, test_size=test_size, random_state=random_state, stratify=y)


def build_preprocessor(*, include_health=False):
    """Build an unfitted transformer; all learned statistics must use training data.

    Unknown categories produce an all-zero block for that feature at inference.
    Imputation is included for future missing values; no missing values were found
    in the supplied CSV. Scaling supports linear and distance-based baselines.
    """
    numeric_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler()),
    ])
    categorical_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False)),
    ])
    return ColumnTransformer([
        ('numeric', numeric_pipeline, NUMERIC),
        ('categorical', categorical_pipeline,
         CATEGORICAL + (['Health_condition'] if include_health else [])),
    ], remainder='drop', verbose_feature_names_out=True)
