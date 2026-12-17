
from unittest.mock import patch

from app.schemas.requirement import Requirement
from app.schemas.test_case import TestCase
from app.services.workflow import run_testpilot


def test_complete_testpilot_workflow():

    requirement = Requirement(
        requirement_id="REQ-LOGIN-001",
        title="User Login",
        description="Registered users should log in with valid credentials.",
        acceptance_criteria=[
            "User should log in successfully with valid credentials.",
            "System should reject invalid credentials.",
        ],
    )

    test_case = TestCase(
        test_case_id="TC-001",
        requirement_id="REQ-LOGIN-001",
        title="Login with valid credentials",
        scenario="Verify successful login using valid credentials.",
        test_type="positive",
        steps=[
            "Open login page.",
            "Enter valid credentials.",
            "Click login.",
        ],
        expected_result="User successfully reaches the dashboard.",
    )

    with patch(
        "app.services.agent_nodes.generate_test_cases",
        return_value=[test_case],
    ) as mock_generator:

        result = run_testpilot(requirement)

    assert result["requirement_id"] == "REQ-LOGIN-001"

    assert "requirement_analysis" in result
    assert "generated_test_cases" in result
    assert "evaluation_report" in result

    assert len(result["generated_test_cases"]) == 1

    assert result["generated_test_cases"][0]["test_case_id"] == "TC-001"

    assert result["evaluation_report"]["summary"]["total_test_cases"] == 1

    mock_generator.assert_called_once_with(requirement)


def test_workflow_handles_empty_generated_test_cases():

    requirement = Requirement(
        requirement_id="REQ-LOGIN-002",
        title="User Login",
        description="Registered users should log in with valid credentials.",
        acceptance_criteria=[
            "User should log in successfully with valid credentials.",
        ],
    )

    with patch(
        "app.services.agent_nodes.generate_test_cases",
        return_value=[],
    ):

        result = run_testpilot(requirement)

    assert result["generated_test_cases"] == []
    assert result["evaluation_report"]["summary"]["total_test_cases"] == 0


def test_workflow_handles_generation_failure(monkeypatch):

    requirement = Requirement(
        requirement_id="REQ-ERROR-001",
        title="Product Search",
        description="Users should be able to search for products.",
        acceptance_criteria=[
            "Users should see relevant products."
        ],
    )

    def fail_generation(requirement):
        raise ValueError("LLM generation failed")

    def fail_evaluation(requirement, test_cases):
        raise AssertionError(
            "Evaluation should not run after generation failure"
        )

    monkeypatch.setattr(
        "app.services.agent_nodes.generate_test_cases",
        fail_generation,
    )

    monkeypatch.setattr(
        "app.services.agent_nodes.generate_evaluation_report",
        fail_evaluation,
    )

    result = run_testpilot(requirement)

    assert result["error"] == "Test-case generation failed. Check application logs."
    assert result["generated_test_cases"] == []
    assert result["evaluation_report"] == {}
