"""Milestone 3: compare fixed baselines, select by training CV, evaluate once."""

import hashlib
import json
import platform
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, classification_report,
                             confusion_matrix, f1_score, precision_score, recall_score,
                             roc_auc_score, make_scorer)
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from src.preprocessing import DATA_PATH, PROJECT_ROOT, build_preprocessor, load_dataset, split_dataset

SEED = 42
SCORING = {'f1': make_scorer(f1_score, zero_division=0),
           'precision': make_scorer(precision_score, zero_division=0),
           'recall': make_scorer(recall_score, zero_division=0),
           'average_precision': 'average_precision', 'roc_auc': 'roc_auc',
           'accuracy': 'accuracy'}


def baseline_models():
    """Fixed candidates chosen before inspecting test performance; no tuning."""
    return {
        'Dummy (majority)': DummyClassifier(strategy='most_frequent'),
        'Logistic regression': LogisticRegression(max_iter=2000, random_state=SEED),
        'Logistic regression (balanced)': LogisticRegression(
            max_iter=2000, class_weight='balanced', random_state=SEED),
        'Decision tree (balanced)': DecisionTreeClassifier(
            max_depth=5, min_samples_leaf=20, class_weight='balanced', random_state=SEED),
        'Random forest (balanced)': RandomForestClassifier(
            n_estimators=200, min_samples_leaf=5, class_weight='balanced',
            random_state=SEED, n_jobs=1),
        'Histogram gradient boosting': HistGradientBoostingClassifier(
            max_iter=100, max_leaf_nodes=15, min_samples_leaf=20, random_state=SEED),
    }


def run_experiment(output_dir=None):
    """Select by mean positive-class F1, then AP, then alphabetical name.

    Preprocessing is freshly fitted inside every CV fold. The existing 80/20
    split is reproduced from raw data. The test set never participates in
    selecting the candidate or its threshold. Artifacts are overwritten on rerun.
    """
    frame = load_dataset()
    X_train, X_test, y_train, y_test = split_dataset(frame)
    assert set(X_train.index).isdisjoint(X_test.index)
    assert 'Health_condition' not in X_train and 'Depression' not in X_train
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    pipelines = {}
    summary, fold_records = [], []
    for name, estimator in baseline_models().items():
        print(f'Cross-validating: {name}', flush=True)
        pipeline = Pipeline([('preprocessor', build_preprocessor()), ('model', estimator)])
        pipelines[name] = pipeline
        scores = cross_validate(pipeline, X_train, y_train, cv=cv, scoring=SCORING,
                                n_jobs=1, error_score='raise')
        result = {'model': name}
        for metric in SCORING:
            values = scores[f'test_{metric}']
            result[f'{metric}_mean'] = float(np.mean(values))
            result[f'{metric}_std'] = float(np.std(values, ddof=1))
        summary.append(result)
        for fold in range(5):
            fold_records.append({'model': name, 'fold': fold + 1,
                                 **{m: float(scores[f'test_{m}'][fold]) for m in SCORING}})

    comparison = pd.DataFrame(summary).sort_values(
        ['f1_mean', 'average_precision_mean', 'model'], ascending=[False, False, True]
    ).reset_index(drop=True)
    selected_name = comparison.iloc[0]['model']
    selected = pipelines[selected_name]
    selected.fit(X_train, y_train)
    predictions = selected.predict(X_test)
    probabilities = selected.predict_proba(X_test)[:, list(selected.classes_).index(1)]
    metrics = {
        'f1': f1_score(y_test, predictions, zero_division=0),
        'precision': precision_score(y_test, predictions, zero_division=0),
        'recall': recall_score(y_test, predictions, zero_division=0),
        'accuracy': accuracy_score(y_test, predictions),
        'average_precision': average_precision_score(y_test, probabilities),
        'roc_auc': roc_auc_score(y_test, probabilities),
    }
    matrix = confusion_matrix(y_test, predictions, labels=[0, 1])
    report = classification_report(y_test, predictions, labels=[0, 1],
                                   target_names=['No', 'Yes'], output_dict=True, zero_division=0)
    output_dir = Path(output_dir) if output_dir else PROJECT_ROOT / 'artifacts' / 'models'
    output_dir.mkdir(parents=True, exist_ok=True)
    comparison.to_csv(output_dir / 'cv_comparison.csv', index=False)
    pd.DataFrame(fold_records).to_csv(output_dir / 'cv_fold_scores.csv', index=False)
    pd.DataFrame({'actual': y_test, 'predicted': predictions, 'probability_yes': probabilities}
                 ).to_csv(output_dir / 'test_predictions.csv', index_label='source_row')
    pd.DataFrame({'source_row': X_train.index}).to_csv(output_dir / 'train_rows.csv', index=False)
    joblib.dump(selected, output_dir / 'best_model.joblib')
    metadata = {
        'selected_model': selected_name,
        'selection_rule': 'Highest mean training CV F1; ties by mean average precision, then model name',
        'validation': '5-fold shuffled stratified CV within training set',
        'positive_class': 'Yes=1', 'include_health': False,
        'random_state': SEED, 'test_size': 0.2,
        'threshold_policy': 'Use estimator default predict; no threshold tuning',
        'train_records': len(X_train), 'test_records': len(X_test),
        'input_features': X_train.columns.tolist(),
        'dataset_sha256': hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
        'test_metrics': metrics, 'confusion_matrix': matrix.tolist(),
        'classification_report': report,
        'versions': {'python': platform.python_version(), 'sklearn': sklearn.__version__,
                     'pandas': pd.__version__, 'numpy': np.__version__, 'joblib': joblib.__version__},
        'limitations': ['Full dataset was explored in EDA before splitting.',
                       'Health_condition excluded pending definition and leakage review.',
                       'Internal comparison only; labels and collection method unverified.'],
    }
    (output_dir / 'evaluation.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(f'Selected: {selected_name}; test F1={metrics["f1"]:.4f}', flush=True)
    return comparison, metadata, selected


if __name__ == '__main__':
    run_experiment()
