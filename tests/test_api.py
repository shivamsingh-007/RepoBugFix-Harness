"""
Integration test for API routes.
Tests health endpoint and task endpoint behavior.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


class TestHealthEndpoint:
    def test_health_returns_ok(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"

    def test_health_response_shape(self):
        response = client.get("/health")
        data = response.json()
        assert isinstance(data, dict)
        assert "status" in data


class TestTaskEndpoints:
    def test_create_task_returns_501(self):
        response = client.post("/tasks", json={
            "repo_url": "https://github.com/example/repo",
            "issue_body": "fix the bug",
        })
        assert response.status_code == 501

    def test_get_task_returns_501(self):
        response = client.get("/tasks/some-id")
        assert response.status_code == 501

    def test_get_trace_returns_501(self):
        response = client.get("/tasks/some-id/trace")
        assert response.status_code == 501
