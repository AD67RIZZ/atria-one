"""Offline backend tests: the model and web responses are mocked."""
import json
import threading
import unittest
import sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import local_server as app

class BackendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = app.make_server(0)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
    def request(self, path, data=None, headers=None):
        h = {"Content-Type": "application/json", "X-Atria-Local": "1"}
        h.update(headers or {})
        with urlopen(Request(self.url + path, headers=h, data=None if data is None else json.dumps(data).encode()), timeout=5) as r:
            return json.loads(r.read())
    def test_status(self):
        with patch.object(app, "model_names", return_value=["test-model"]):
            self.assertEqual(self.request("/api/status")["models"], ["test-model"])
    def test_origin(self):
        with self.assertRaises(HTTPError) as e:
            self.request("/api/progress", {"counts": {}}, {"Origin": "https://unrelated.example"})
        self.assertEqual(e.exception.code, 403)
    def test_progress(self):
        self.assertTrue(self.request("/api/progress", {"counts": {"neuro": 4}})["ok"])
        self.assertIn("every 1", self.request("/api/schedule", {"minutes": 1})["message"])
        self.assertIn("neuro: 4", self.request("/api/schedule")["last"])
        self.request("/api/schedule", {"minutes": 0})
    def test_read_allowlist(self):
        with self.assertRaises(HTTPError):
            self.request("/api/read", {"site": "https://example.com/"})
    def test_reader(self):
        with patch.object(app, "fetch", return_value="<h1>Example</h1><script>hidden()</script><p>Useful text</p>"):
            result = self.request("/api/read", {"site": "python"})
            self.assertIn("Useful text", result["text"])
            self.assertNotIn("hidden()", result["text"])
    def test_chat_mock(self):
        with patch.object(app, "model_names", return_value=["test-model"]), patch.object(app, "fetch", return_value='{"message":{"content":"Example local answer"}}'):
            result = self.request("/api/chat", {"model":"test-model","messages":[{"role":"user","content":"Explain gravity."}]})
            self.assertEqual(result["answer"], "Example local answer")
    def test_invalid_chat(self):
        with patch.object(app, "model_names", return_value=["test-model"]):
            with self.assertRaises(HTTPError):
                self.request("/api/chat", {"model":"test-model","messages":[{"role":"system","content":"bad role"}]})
    def test_static(self):
        with urlopen(self.url+"/", timeout=5) as r:
            self.assertIn(b"Atria", r.read())
        with self.assertRaises(HTTPError):
            urlopen(self.url+"/local_server.py", timeout=5)

if __name__ == "__main__":
    unittest.main()
