from app.schemas.requirement import Requirement
from app.schemas.test_case import TestCase
from app.services.evaluation_report import generate_evaluation_report


def test_combined_evaluation_report():
    requirement = Requirement(
        requirement_id="REQ-LOGIN-001",
        title="User Login",
        description="Registered users should log in with valid credentials.",
        acceptance_criteria=[
            "User should log in successfully with valid credentials.",
            "System should reject invalid credentials.",
        ],
    )

    test_cases = [
        TestCase(
            test_case_id="TC-001",
            requirement_id="REQ-LOGIN-001",
            title="Login with valid credentials",
            scenario="Verify successful login using valid credentials.",
            test_type="positive",
            steps=[
                "Open login page.",
                "Enter valid email and password.",
                "Click login.",
            ],
            expected_result="User successfully reaches the dashboard.",
        ),
        TestCase(
            test_case_id="TC-002",
            requirement_id="REQ-LOGIN-001",
            title="Login with invalid credentials",
            scenario="Verify login rejection using invalid credentials.",
            test_type="negative",
            steps=[
                "Open login page.",
                "Enter invalid credentials.",
                "Click login.",
            ],
            expected_result="System rejects login and displays an error.",
        ),
    ]

    report = generate_evaluation_report(requirement, test_cases)

    assert report["requirement_id"] == "REQ-LOGIN-001"

    assert report["summary"]["total_test_cases"] == 2
    assert "requirement_coverage" in report["summary"]
    assert "average_completeness" in report["summary"]
    assert "duplicate_rate" in report["summary"]

    assert "coverage" in report
    assert "completeness" in report
    assert "duplicates" in report


def test_evaluation_report_with_empty_test_cases():
    requirement = Requirement(
        requirement_id="REQ-LOGIN-002",
        title="User Login",
        description="Registered users should log in with valid credentials.",
        acceptance_criteria=[
            "User should log in successfully with valid credentials.",
        ],
    )

    report = generate_evaluation_report(requirement, [])

    assert report["summary"]["total_test_cases"] == 0
    assert report["summary"]["requirement_coverage"] == 0
    assert report["summary"]["average_completeness"] == 0
    assert report["summary"]["duplicate_rate"] == 0