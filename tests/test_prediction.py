"""Input-contract and actual saved-pipeline integration checks."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import sklearn

from src.prediction import Predictor, prepare_model, validate_record, PROJECT_ROOT


class PredictionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.model_dir = prepare_model(cls.directory.name)
        cls.predictor = Predictor(cls.model_dir)
        cls.record = json.loads((PROJECT_ROOT / 'examples/student.json').read_text())

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_matches_pipeline_and_survives_reload(self):
        frame, _ = validate_record(self.record)
        expected = self.predictor.pipeline.predict(frame)[0]
        result = self.predictor.predict(self.record)
        self.assertEqual(result['predicted_dataset_label'], 'Yes' if expected else 'No')
        self.assertAlmostEqual(result['model_score_yes'], self.predictor.pipeline.predict_proba(frame)[0, 1])
        self.assertEqual(result, Predictor(self.model_dir).predict(self.record))

    def test_missing_values_use_training_imputation(self):
        result = self.predictor.predict(dict(self.record, Age=None, Gender=' '))
        self.assertTrue(np.isfinite(result['model_score_yes']))
        self.assertEqual(len(result['warnings']), 2)

    def test_unknown_category_is_explicit(self):
        result = self.predictor.predict(dict(self.record, Home_division='New division'))
        self.assertTrue(any('unseen category' in x for x in result['warnings']))

    def test_invalid_numeric_values(self):
        for key, value in [('Age', -1), ('Age', True), ('Age', 20.5), ('Age', 'nan'),
                           ('CGPA', 4.1), ('Cost_without_study', float('inf')),
                           ('Current_semester', -1), ('Gender', ['Female'])]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                self.predictor.predict(dict(self.record, **{key: value}))

    def test_schema_rejects_missing_and_unexpected_fields(self):
        for record in [{}, [], dict(self.record, Depression='Yes'),
                       {k: v for k, v in self.record.items() if k != 'Age'},
                       {k: None for k in self.record}]:
            with self.subTest(record=record), self.assertRaises(ValueError):
                validate_record(record)

    def test_numeric_strings_and_whitespace(self):
        result = self.predictor.predict(dict(self.record, Age='22', Gender=' Female '))
        self.assertEqual(result, self.predictor.predict(self.record))

    def test_outside_observed_range_is_reported(self):
        result = self.predictor.predict(dict(self.record, Age=29))
        self.assertTrue(any('outside observed' in x for x in result['warnings']))

    def test_bundle_is_training_only(self):
        self.assertEqual(self.predictor.metadata['train_records'], 3571)
        self.assertFalse(self.predictor.metadata['test_evaluated'])
        self.assertFalse(self.predictor.metadata['include_health'])

    def test_missing_bundle_message(self):
        with self.assertRaisesRegex(FileNotFoundError, 'prepare-model'):
            Predictor(Path(self.directory.name) / 'missing')

    def test_incompatible_bundle_is_rejected_before_loading(self):
        with tempfile.TemporaryDirectory() as path:
            directory = Path(path)
            (directory / 'pipeline.joblib').touch()
            (directory / 'metadata.json').write_text(json.dumps({
                'sklearn_version': sklearn.__version__ + '-different', 'numpy_version': np.__version__}))
            with self.assertRaisesRegex(ValueError, 'versions differ'):
                Predictor(directory)


if __name__ == '__main__':
    unittest.main()
