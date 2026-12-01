"""Training-only nested validation, threshold selection and error analysis."""

import hashlib
import json
import platform

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline

from src.preprocessing import DATA_PATH, PROJECT_ROOT, build_preprocessor, load_dataset, split_dataset

SEED = 42
THRESHOLDS = np.round(np.arange(0.15, 0.751, 0.025), 3)


def make_search():
    pipeline = Pipeline([('preprocessor', build_preprocessor()),
                         ('model', LogisticRegression(max_iter=2000, random_state=SEED))])
    grid = [
        {'model': [LogisticRegression(max_iter=2000, random_state=SEED)],
         'model__C': [0.1, 1.0, 10.0], 'model__class_weight': [None, 'balanced']},
        {'model': [RandomForestClassifier(n_estimators=150, class_weight='balanced',
                                         random_state=SEED, n_jobs=1)],
         'model__max_depth': [None, 8], 'model__min_samples_leaf': [5, 15],
         'model__max_features': ['sqrt', 0.75]},
    ]
    return GridSearchCV(pipeline, grid, scoring='f1',
                        cv=StratifiedKFold(3, shuffle=True, random_state=SEED),
                        refit=True, n_jobs=1, error_score='raise')


def choose_threshold(y, probability):
    table = pd.DataFrame([
        {'threshold': float(t),
         'f1': f1_score(y, probability >= t, zero_division=0),
         'precision': precision_score(y, probability >= t, zero_division=0),
         'recall': recall_score(y, probability >= t, zero_division=0)}
        for t in THRESHOLDS])
    ranked = table.assign(distance=(table.threshold - 0.5).abs()).sort_values(
        ['f1', 'distance', 'threshold'], ascending=[False, True, False])
    return float(ranked.iloc[0].threshold), table


def metrics(y, prediction, probability):
    tn, fp, fn, tp = confusion_matrix(y, prediction, labels=[0, 1]).ravel()
    return {'n': int(len(y)), 'positive': int(np.sum(y)),
            'f1': float(f1_score(y, prediction, zero_division=0)),
            'precision': float(precision_score(y, prediction, zero_division=0)),
            'recall': float(recall_score(y, prediction, zero_division=0)),
            'average_precision': float(average_precision_score(y, probability)),
            'roc_auc': float(roc_auc_score(y, probability)) if len(np.unique(y)) == 2 else None,
            'tn': int(tn), 'fp': int(fp), 'fn': int(fn), 'tp': int(tp)}


def predict_tuned(bundle, raw_features):
    """Use the saved threshold, rather than the pipeline's default predict rule."""
    probability = bundle['pipeline'].predict_proba(raw_features)[:, 1]
    return (probability >= bundle['threshold']).astype(int), probability


def run_tuning():
    frame = load_dataset()
    X, X_holdout, y, _ = split_dataset(frame)
    assert set(X.index).isdisjoint(X_holdout.index)
    output = PROJECT_ROOT / 'artifacts' / 'tuning'
    output.mkdir(parents=True, exist_ok=True)
    outer = StratifiedKFold(5, shuffle=True, random_state=SEED)
    records, selections = [], []
    for fold, (train_pos, valid_pos) in enumerate(outer.split(X, y), 1):
        print(f'Nested fold {fold}/5: search 14 candidates using inner 3-fold CV', flush=True)
        Xt, Xv = X.iloc[train_pos], X.iloc[valid_pos]
        yt, yv = y.iloc[train_pos], y.iloc[valid_pos]
        search = make_search().fit(Xt, yt)
        best = search.best_estimator_
        inner_probability = cross_val_predict(clone(best), Xt, yt,
            cv=StratifiedKFold(3, shuffle=True, random_state=SEED + 1),
            method='predict_proba', n_jobs=1)[:, 1]
        threshold, _ = choose_threshold(yt, inner_probability)
        probability = best.predict_proba(Xv)[:, 1]
        baseline = Pipeline([('preprocessor', build_preprocessor()),
            ('model', RandomForestClassifier(n_estimators=200, min_samples_leaf=5,
                    class_weight='balanced', random_state=SEED, n_jobs=1))]).fit(Xt, yt)
        baseline_probability = baseline.predict_proba(Xv)[:, 1]
        selections.append({'fold': fold, 'threshold': threshold,
                           'params': {k: str(v) for k, v in search.best_params_.items()}})
        for pos, actual, prob, base_prob in zip(valid_pos, yv, probability, baseline_probability):
            records.append({'source_row': int(X.index[pos]), 'fold': fold, 'actual': int(actual),
                            'probability_yes': float(prob), 'threshold': threshold,
                            'predicted': int(prob >= threshold), 'default_predicted': int(prob >= 0.5),
                            'baseline_probability': float(base_prob),
                            'baseline_predicted': int(base_prob >= 0.5)})

    oof = pd.DataFrame(records).set_index('source_row').loc[X.index].rename_axis('source_row')
    assert len(oof) == len(X) and oof.index.is_unique
    summary = pd.DataFrame([
        {'method': name, **metrics(oof.actual, oof[pred], oof[prob])}
        for name, pred, prob in [
            ('Milestone 3 random forest', 'baseline_predicted', 'baseline_probability'),
            ('Nested search: default threshold', 'default_predicted', 'probability_yes'),
            ('Nested search: tuned threshold', 'predicted', 'probability_yes')]])
    fold_metrics = pd.DataFrame([
        {'fold': int(fold), **metrics(group.actual, group.predicted, group.probability_yes)}
        for fold, group in oof.groupby('fold')])

    # Group summaries use only predictions from outer validation folds.
    group_rows = []
    for feature in ['Gender', 'Age']:
        groups = (pd.cut(X.Age, [16, 19, 22, 25, np.inf],
                        labels=['17-19', '20-22', '23-25', '26+'])
                  if feature == 'Age' else X[feature])
        for group in groups.dropna().unique():
            subset = oof.loc[groups == group]
            result = metrics(subset.actual, subset.predicted, subset.probability_yes)
            result['false_positive_rate'] = result['fp'] / (result['fp'] + result['tn']) if result['fp'] + result['tn'] else None
            group_rows.append({'feature': feature, 'group': str(group), **result})
    group_table = pd.DataFrame(group_rows)
    errors = oof.join(X)
    errors['outcome'] = np.select([
        (errors.actual == 1) & (errors.predicted == 0),
        (errors.actual == 0) & (errors.predicted == 1),
        (errors.actual == 1) & (errors.predicted == 1)], ['FN', 'FP', 'TP'], default='TN')

    print('Fit final search on all training rows; holdout remains unused.', flush=True)
    final_search = make_search().fit(X, y)
    final_pipeline = final_search.best_estimator_
    final_oof = cross_val_predict(clone(final_pipeline), X, y,
        cv=StratifiedKFold(5, shuffle=True, random_state=SEED + 1),
        method='predict_proba', n_jobs=1)[:, 1]
    threshold, threshold_table = choose_threshold(y, final_oof)
    bundle = {'pipeline': final_pipeline, 'threshold': threshold, 'positive_class': 1,
              'input_features': X.columns.tolist()}
    joblib.dump(bundle, output / 'tuned_model.joblib')
    reloaded = joblib.load(output / 'tuned_model.joblib')
    np.testing.assert_array_equal(predict_tuned(bundle, X.iloc[:10])[0],
                                  predict_tuned(reloaded, X.iloc[:10])[0])
    for name, table in {'nested_oof_predictions': oof, 'nested_comparison': summary,
                        'nested_fold_metrics': fold_metrics, 'subgroup_metrics': group_table,
                        'error_analysis': errors, 'threshold_comparison': threshold_table,
                        'final_search_results': pd.DataFrame(final_search.cv_results_)}.items():
        indexed = name in ['nested_oof_predictions', 'error_analysis']
        table.to_csv(output / f'{name}.csv', index=indexed,
                     index_label='source_row' if indexed else None)
    metadata = {
        'final_model': type(final_pipeline.named_steps['model']).__name__,
        'final_params': {k: str(v) for k, v in final_search.best_params_.items()},
        'threshold': threshold, 'threshold_rule': 'Maximize OOF F1; ties closest to 0.5 then higher threshold',
        'nested_comparison': summary.to_dict(orient='records'), 'outer_selections': selections,
        'training_rows': len(X), 'holdout_evaluated': False, 'include_health': False,
        'retain_milestone3_baseline': bool(summary.iloc[2].f1 <= summary.iloc[0].f1),
        'dataset_sha256': hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
        'versions': {'python': platform.python_version(), 'sklearn': sklearn.__version__,
                     'pandas': pd.__version__, 'numpy': np.__version__, 'joblib': joblib.__version__},
        'limitations': ['Training data and original holdout were previously explored.',
            'Nested OOF evaluates the tuning procedure, not the specific final fitted model.',
            'Final threshold table reuses training labels for selection and is optimistic.',
            'Subgroup summaries are exploratory, not a fairness certification.',
            'Dataset provenance, target definition and Health_condition remain unresolved.']}
    (output / 'tuning_summary.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(summary.to_string(index=False), flush=True)
    print(f'Final model: {metadata["final_model"]}; threshold={threshold}', flush=True)
    return summary, group_table, threshold_table, metadata


if __name__ == '__main__':
    run_tuning()
