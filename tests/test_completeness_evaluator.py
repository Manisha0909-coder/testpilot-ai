from app.schemas.test_case import TestCase
from app.services.completeness_evaluator import (
    evaluate_test_case_completeness,
)


def create_test_case(test_case_id: str) -> TestCase:
    return TestCase(
        test_case_id=test_case_id,
        requirement_id="REQ-LOGIN-001",
        title="Valid Login with Correct Credentials",
        scenario="Verify login using valid email and password.",
        test_type="positive",
        preconditions=["User is registered."],
        steps=[
            "Open the login page.",
            "Enter valid email and password.",
            "Click the login button.",
        ],
        test_data={
            "email": "user@example.com",
            "password": "ValidPass123",
        },
        expected_result="User successfully logs in.",
    )


def test_all_completeness_checks_pass():
    test_case = create_test_case("TC-001")

    result = evaluate_test_case_completeness([test_case])

    assert result["total_test_cases"] == 1
    assert result["complete_test_cases"] == 1
    assert result["incomplete_test_cases"] == 0
    assert result["average_completeness_score"] == 100.0


def test_multiple_test_cases_are_evaluated():
    test_cases = [
        create_test_case("TC-001"),
        create_test_case("TC-002"),
    ]

    result = evaluate_test_case_completeness(test_cases)

    assert result["total_test_cases"] == 2
    assert len(result["test_case_results"]) == 2
    assert result["average_completeness_score"] == 100.0


def test_empty_test_case_list():
    result = evaluate_test_case_completeness([])

    assert result["total_test_cases"] == 0
    assert result["average_completeness_score"] == 0
    assert result["complete_test_cases"] == 0
    assert result["incomplete_test_cases"] == 0


def test_empty_preconditions_and_test_data_are_allowed():
    test_case = create_test_case("TC-003")
    test_case.preconditions = []
    test_case.test_data = {}

    result = evaluate_test_case_completeness([test_case])

    assert result["test_case_results"][0]["is_complete"] is True
    