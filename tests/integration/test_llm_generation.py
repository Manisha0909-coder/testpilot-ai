
import pytest

from app.schemas.requirement import Requirement
from app.services.test_case_generator import generate_test_cases


@pytest.mark.integration
def test_real_llm_generates_login_test_cases():

    requirement = Requirement(
        requirement_id="REQ-LOGIN-001",
        title="User Login",
        description=(
            "A registered user should be able to log in "
            "using a valid email address and password."
        ),
        acceptance_criteria=[
            "User should log in successfully with valid credentials.",
            "System should reject invalid credentials.",
            "Email and password are required fields.",
        ],
    )

    test_cases = generate_test_cases(requirement)

    assert len(test_cases) > 0

    for case in test_cases:
        assert case.requirement_id == requirement.requirement_id
        assert case.title
        assert case.steps
        assert case.expected_result

        print(f"\nTest Case: {case.test_case_id}")
        print(f"Title: {case.title}")
        print(f"Type: {case.test_type.value}")
        print(f"Expected: {case.expected_result}")
