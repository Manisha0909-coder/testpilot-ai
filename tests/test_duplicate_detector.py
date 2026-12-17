from app.schemas.test_case import TestCase
from app.services.duplicate_detector import detect_duplicate_test_cases


def create_test_case(
    test_case_id: str,
    title: str,
    scenario: str,
    expected_result: str,
    requirement_id: str = "REQ-LOGIN-001",
) -> TestCase:
    return TestCase(
        test_case_id=test_case_id,
        requirement_id=requirement_id,
        title=title,
        scenario=scenario,
        test_type="negative",
        steps=["Open login page.", "Enter incorrect credentials."],
        expected_result=expected_result,
    )


def test_similar_test_cases_are_detected_as_duplicates():
    test_cases = [
        create_test_case(
            "TC-001",
            "Login with invalid password",
            "Verify login fails with incorrect password.",
            "System rejects login and displays an error.",
        ),
        create_test_case(
            "TC-002",
            "Login rejection with incorrect password",
            "Verify system rejects login when password is invalid.",
            "System displays an error and rejects login.",
        ),
    ]

    result = detect_duplicate_test_cases(test_cases)

    assert result["duplicate_pairs"] == 1
    assert result["duplicates"][0]["test_case_id_1"] == "TC-001"
    assert result["duplicates"][0]["test_case_id_2"] == "TC-002"


def test_different_requirements_are_not_compared():
    test_cases = [
        create_test_case(
            "TC-001",
            "Login with invalid password",
            "Verify login fails with incorrect password.",
            "System rejects login.",
            "REQ-LOGIN-001",
        ),
        create_test_case(
            "TC-002",
            "Login with invalid password",
            "Verify login fails with incorrect password.",
            "System rejects login.",
            "REQ-LOGIN-002",
        ),
    ]

    result = detect_duplicate_test_cases(test_cases)

    assert result["compared_pairs"] == 0
    assert result["duplicate_pairs"] == 0


def test_empty_test_case_list():
    result = detect_duplicate_test_cases([])

    assert result["total_test_cases"] == 0
    assert result["compared_pairs"] == 0
    assert result["duplicate_pairs"] == 0
    assert result["duplicate_rate"] == 0


def test_duplicate_rate_is_calculated():
    test_cases = [
        create_test_case(
            "TC-001",
            "Login with invalid password",
            "Verify login fails with incorrect password.",
            "System rejects login and displays an error.",
        ),
        create_test_case(
            "TC-002",
            "Login rejection with incorrect password",
            "Verify system rejects login when password is invalid.",
            "System displays an error and rejects login.",
        ),
        create_test_case(
            "TC-003",
            "Login with valid credentials",
            "Verify registered user can log in successfully.",
            "User reaches the dashboard.",
        ),
    ]

    result = detect_duplicate_test_cases(test_cases)

    assert result["compared_pairs"] == 3
    assert result["duplicate_pairs"] == 1
    assert result["duplicate_rate"] == 33.33