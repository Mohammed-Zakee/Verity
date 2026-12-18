"""API contract checks that run without a browser or network access.

Run from the repository root: python -m pytest tests/
"""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ApiChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = load("backend/app.py", "verity_backend_under_test").app.test_client()

    def test_health(self):
        r = self.client.get("/api/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["status"], "ok")

    def test_scrape_requires_company_and_location(self):
        for body in ({}, {"company": "Cafe"}, {"location": "Colombo"}, {"company": " ", "location": " "}):
            r = self.client.post("/api/scrape", json=body)
            self.assertEqual(r.status_code, 400, body)
            self.assertIn("error", r.get_json())

    def test_cors_preflight(self):
        r = self.client.open("/api/scrape", method="OPTIONS", headers={
            "Origin": "https://example.com", "Access-Control-Request-Method": "POST"})
        self.assertLess(r.status_code, 400)

    def test_root_entry_point_exposes_the_same_app(self):
        root_app = load("app.py", "verity_root_entry").app
        self.assertEqual(sorted(str(r) for r in root_app.url_map.iter_rules()),
                         sorted(str(r) for r in self.client.application.url_map.iter_rules()))


if __name__ == "__main__":
    unittest.main()
