"""HTTP integration checks for the local browser interface."""
import json
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

from frontend.server import create_server
from src.prediction import Predictor, PROJECT_ROOT, prepare_model


class FrontendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.predictor = Predictor(prepare_model(cls.directory.name))
        cls.server = create_server(0, cls.predictor)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'
        cls.record = json.loads((PROJECT_ROOT / 'examples/student.json').read_text())

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()
        cls.directory.cleanup()

    def request(self, path, body=None, content_type='application/json'):
        request = Request(self.url + path,
                          data=json.dumps(body).encode() if body is not None else None,
                          headers={'Content-Type': content_type})
        try:
            response = urlopen(request, timeout=15)
        except HTTPError as error:
            response = error
        with response:
            return response.status, response.read()

    def test_page_and_assets(self):
        for path in ['/', '/styles.css', '/app.js']:
            status, body = self.request(path)
            self.assertEqual(status, 200)
            self.assertTrue(body)

    def test_predictions_match_python_interface(self):
        status, body = self.request('/api/predict', self.record)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), self.predictor.predict(self.record))

    def test_validation_errors(self):
        status, body = self.request('/api/predict', dict(self.record, CGPA=5))
        self.assertEqual(status, 400)
        self.assertIn('CGPA', json.loads(body)['error'])

    def test_missing_and_unknown_inputs(self):
        status, body = self.request('/api/predict', dict(self.record, Age=None, Gender='New category'))
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(body)['warnings']), 2)

    def test_all_missing_and_empty_records_rejected(self):
        for record in [{}, {key: None for key in self.record}]:
            status, _ = self.request('/api/predict', record)
            self.assertEqual(status, 400)

    def test_static_files_are_allowlisted(self):
        for path in ['/server.py', '/../src/prediction.py', '/artifacts/prediction/pipeline.joblib']:
            self.assertEqual(self.request(path)[0], 404)

    def test_non_json_request_rejected(self):
        self.assertEqual(self.request('/api/predict', self.record, 'text/plain')[0], 415)

    def test_unavailable_model_returns_setup_message(self):
        server = create_server(0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        request = Request(f'http://127.0.0.1:{server.server_port}/api/predict',
                          data=json.dumps(self.record).encode(), headers={'Content-Type': 'application/json'})
        try:
            with patch('frontend.server.Predictor', side_effect=ValueError('Version mismatch')):
                with self.assertRaises(HTTPError) as caught:
                    urlopen(request, timeout=15)
                self.assertEqual(caught.exception.code, 503)
                with caught.exception as response:
                    self.assertIn('prepare-model', json.loads(response.read())['error'])
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == '__main__':
    unittest.main()
