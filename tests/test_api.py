"""
LazyFlow AI - API Test Suite
Tests FastAPI REST endpoints using TestClient.
"""
from pathlib import Path
import unittest
from fastapi.testclient import TestClient

from backend.app import app

client = TestClient(app)
SAMPLE_MESSY_DIR = Path(__file__).resolve().parent.parent / "sample_data" / "sample_messy_folder"


class TestLazyFlowAPI(unittest.TestCase):
    def test_health_endpoint(self):
        response = client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "online")
        self.assertTrue(data["ollama_connected"])
        self.assertTrue(data["gemma3_detected"])

    def test_dashboard_stats_endpoint(self):
        response = client.get("/api/dashboard/stats")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertIn("active_model", data)
        self.assertIn("recent_activities", data)


    def test_serve_frontend_index(self):
        response = client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("LazyFlow AI", response.text)

    def test_organizer_scan_endpoint(self):
        response = client.post(
            "/api/organizer/scan",
            json={"folder_path": str(SAMPLE_MESSY_DIR), "recursive": False},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertGreater(data["total_files"], 0)
        self.assertIn("categories", data)

    def test_organizer_preview_endpoint(self):
        response = client.post(
            "/api/organizer/preview",
            json={"folder_path": str(SAMPLE_MESSY_DIR), "structure_type": "by_category"},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertGreater(len(data["preview_actions"]), 0)
        self.assertTrue(data["approval_required"])

    def test_namer_analyze_endpoint(self):
        response = client.post(
            "/api/namer/analyze",
            json={
                "folder_path": str(SAMPLE_MESSY_DIR),
                "convention": "snake_case",
                "use_ai": False,  # fast test without waiting for model
            },
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertGreater(len(data["suggestions"]), 0)

    def test_task_extract_endpoint(self):
        test_text = "John must submit the report by Friday at 5 PM. Priority high."
        response = client.post(
            "/api/tasks/extract",
            json={"text": test_text, "model": "gemma3:1b"},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertGreater(len(data["tasks"]), 0)

    def test_search_endpoint(self):
        sample_dir = SAMPLE_MESSY_DIR.parent
        response = client.post(
            "/api/search",
            json={"query": "roadmap", "folder_path": str(sample_dir)},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])

    def test_rules_and_history_endpoints(self):
        r_rules = client.get("/api/rules")
        self.assertEqual(r_rules.status_code, 200)
        self.assertTrue(r_rules.json()["success"])

        r_hist = client.get("/api/history")
        self.assertEqual(r_hist.status_code, 200)
        self.assertTrue(r_hist.json()["success"])


if __name__ == "__main__":
    unittest.main()

