import http.client
import re
import threading
import unittest
import urllib.parse
from http.server import HTTPServer

from reflectwell.webapp import Handler


class TestWebApp(unittest.TestCase):
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.server_thread.join(timeout=5)

    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.server_thread = threading.Thread(
            target=self.server.serve_forever, daemon=True
        )
        self.server_thread.start()

    def _request(self, body: str | None = None, form: dict | None = None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        headers = {}
        if body is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        conn.request("GET", "/") if body is None else conn.request(
            "POST", "/", body=body, headers=headers
        )
        response = conn.getresponse()
        data = response.read().decode("utf-8")
        conn.close()
        return response.status, data

    def test_get_homepage(self):
        status, data = self._request()
        self.assertEqual(status, 200)
        self.assertIn("ReflectWell", data)
        self.assertIn("community support", data)

    def test_post_matches_resource(self):
        form = urllib.parse.urlencode({"statement": "I cannot afford groceries this week"})
        status, data = self._request(body=form)
        self.assertEqual(status, 200)
        self.assertIn("food", data.lower())

    def test_post_clarify_then_pick_option(self):
        form = urllib.parse.urlencode({"statement": "I am having a rough time"})
        _, data = self._request(body=form)
        match = re.search(r'name="session_id" value="([^"]+)"', data)
        self.assertIsNotNone(match)
        session_id = match.group(1)

        first_key = re.search(r'name="choice" value="([^"]+)"', data).group(1)
        choice_form = urllib.parse.urlencode({"session_id": session_id, "choice": first_key})
        _, data2 = self._request(body=choice_form)
        self.assertIn(first_key, data2)

    def test_post_empty_statement_refuses_gracefully(self):
        form = urllib.parse.urlencode({"statement": ""})
        status, data = self._request(body=form)
        self.assertEqual(status, 200)
        self.assertIn("tell us a little more", data.lower())


if __name__ == "__main__":
    unittest.main()
