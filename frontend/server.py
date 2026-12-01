"""Run from the project root: python -m frontend.server."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from src.prediction import Predictor

ROOT = Path(__file__).resolve().parent
ASSETS = {'/': ('index.html', 'text/html'), '/index.html': ('index.html', 'text/html'),
          '/styles.css': ('styles.css', 'text/css'), '/app.js': ('app.js', 'text/javascript')}


def create_server(port=8000, predictor=None):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass  # Do not log student inputs or prediction results.

        def send_body(self, status, body, content_type):
            self.send_response(status)
            self.send_header('Content-Type', content_type + '; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, status, value):
            self.send_body(status, json.dumps(value, allow_nan=False).encode(), 'application/json')

        def do_GET(self):
            asset = ASSETS.get(self.path.split('?')[0])
            if not asset:
                self.send_json(404, {'error': 'Not found.'})
                return
            filename, content_type = asset
            self.send_body(200, (ROOT / filename).read_bytes(), content_type)

        def do_POST(self):
            if self.path != '/api/predict':
                self.send_json(404, {'error': 'Not found.'})
                return
            if self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
                self.send_json(415, {'error': 'Send a JSON input record.'})
                return
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= 32768:
                    raise ValueError('Input must contain a JSON record smaller than 32 KB.')
                record = json.loads(self.rfile.read(length))
            except (ValueError, UnicodeError) as error:
                self.send_json(400, {'error': str(error)})
                return
            try:
                engine = predictor if predictor is not None else Predictor()
            except (ValueError, FileNotFoundError, OSError):
                self.send_json(503, {'error': 'Prediction model is unavailable or incompatible. In your active environment, run: python -m src.prediction --prepare-model. Then try again.'})
                return
            try:
                self.send_json(200, engine.predict(record))
            except ValueError as error:
                self.send_json(400, {'error': str(error)})

    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    server = create_server(args.port)
    print(f'Open http://127.0.0.1:{server.server_port} in your browser. Press Ctrl+C to stop.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
