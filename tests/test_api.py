from fastapi.testclient import TestClient

from app.api.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_generate_test_cases_endpoint(monkeypatch):
    mock_result = {
        "requirement_id": "REQ-TEST-001",
        "requirement_analysis": {"actions": ["search"]},
        "generated_test_cases": [],
        "evaluation_report": {"coverage_percentage": 100.0},
        "error": None,
    }

    def mock_run_testpilot(requirement):
        return mock_result

    monkeypatch.setattr(
        "app.api.main.run_testpilot",
        mock_run_testpilot,
    )

    payload = {
        "requirement_id": "REQ-TEST-001",
        "title": "Product Search",
        "description": "Users should search for products.",
        "priority": "high",
        "acceptance_criteria": [
            "Users should find relevant products."
        ],
    }

    response = client.post(
        "/api/v1/test-cases/generate",
        json=payload,
    )

    assert response.status_code == 200
    assert response.json() == mock_result


def test_generate_test_cases_rejects_invalid_request():
    payload = {
        "requirement_id": "REQ-TEST-001",
        "title": "AB",
        "description": "Short",
        "priority": "invalid",
        "acceptance_criteria": [],
    }

    response = client.post(
        "/api/v1/test-cases/generate",
        json=payload,
    )

    assert response.status_code == 422

def test_generate_test_cases_handles_workflow_failure(monkeypatch):
    def mock_run_testpilot(requirement):
        raise RuntimeError("LLM service unavailable")

    monkeypatch.setattr(
        "app.api.main.run_testpilot",
        mock_run_testpilot,
    )

    payload = {
        "requirement_id": "REQ-TEST-002",
        "title": "Product Search",
        "description": "Users should search for products.",
        "priority": "high",
        "acceptance_criteria": [
            "Users should find relevant products."
        ],
    }

    response = client.post(
        "/api/v1/test-cases/generate",
        json=payload,
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Test case generation failed. Please try again later."
    )