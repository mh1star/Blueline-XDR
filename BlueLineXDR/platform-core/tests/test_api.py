import os
import unittest

try:
    from fastapi.testclient import TestClient
    import main  # platform-core/api-gateway
    HAVE = True
except ImportError:
    HAVE = False


@unittest.skipUnless(HAVE, "fastapi not installed")
class ApiTests(unittest.TestCase):
    def setUp(self):
        os.environ["API_TOKEN"] = "test-token"
        self.c = TestClient(main.app)
        self.h = {"X-API-Token": "test-token"}

    def test_writes_need_token(self):
        r = self.c.post("/api/v1/cases", json={"title": "Case one"})
        self.assertEqual(r.status_code, 401)

    def test_case_and_artifact_flow(self):
        case = self.c.post("/api/v1/cases", json={"title": "Case one"}, headers=self.h).json()
        r = self.c.post("/api/v1/artifacts", headers=self.h, json={
            "case_id": case["case_id"], "kind": "file", "extension": ".exe",
            "source": "disk_image", "severity": "high", "sha256": "a" * 64})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["routed_to"], "case_mgmt")

    def test_ai_unavailable_is_503_not_fake_result(self):
        os.environ.pop("AI_ENGINE_URL", None)
        r = self.c.post("/api/v1/ai/classify", json={}, headers=self.h)
        self.assertEqual(r.status_code, 503)
