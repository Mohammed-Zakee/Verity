"""Compatibility entry point.

The API lives in backend/app.py. This shim keeps `gunicorn app:app` and
`python app.py` working from the repository root for hosts that were set up
before the backend moved into its own folder.
"""
import importlib.util
import os

_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend", "app.py")
_spec = importlib.util.spec_from_file_location("verity_backend", _path)
_backend = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_backend)
app = _backend.app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
