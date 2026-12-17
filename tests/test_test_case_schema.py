
from pydantic import ValidationError

from app.schemas.test_case import TestCase, TestType


def test_valid_test_case():
    test_case = TestCase(
        test_case_id="TC-001",
        requirement_id="REQ-001",
        title="Login with valid credentials",
        scenario="Verify that a registered user can log in.",
        test_type=TestType.POSITIVE,
        priority="high",
        preconditions=["User has an active account"],
        steps=[
            "Open the login page",
            "Enter a registered email",
            "Enter a valid password",
            "Click the login button",
        ],
        test_data={
            "email": "user@example.com",
            "password": "ValidPassword123",
        },
        expected_result="User should successfully reach the dashboard.",
        automation_candidate=True,
    )

    assert test_case.test_case_id == "TC-001"
    assert test_case.test_type == TestType.POSITIVE
    assert len(test_case.steps) == 4


def test_invalid_test_type():
    try:
        TestCase(
            test_case_id="TC-002",
            requirement_id="REQ-001",
            title="Invalid test type",
            scenario="Verify invalid test type validation.",
            test_type="unknown",
            steps=["Open the login page"],
            expected_result="Validation should reject an invalid test type.",
        )
        assert False, "Expected validation error"
    except ValidationError:
        assert True


def test_empty_steps_are_rejected():
    try:
        TestCase(
            test_case_id="TC-003",
            requirement_id="REQ-001",
            title="Test empty steps",
            scenario="Verify that empty steps are rejected.",
            test_type="positive",
            steps=[],
            expected_result="Validation should reject empty steps.",
        )
        assert False, "Expected validation error"
    except ValidationError:
        assert True
