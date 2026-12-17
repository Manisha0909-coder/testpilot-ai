
from pydantic import ValidationError

from app.schemas.requirement import Requirement, Priority


def test_valid_requirement():
    requirement = Requirement(
        requirement_id="REQ-001",
        title="User Login",
        description="Users should log in using registered email and password.",
        priority=Priority.HIGH,
        acceptance_criteria=[
            "Valid credentials should allow login",
            "Invalid credentials should display an error",
        ],
    )

    assert requirement.requirement_id == "REQ-001"
    assert requirement.priority == Priority.HIGH


def test_invalid_priority():
    try:
        Requirement(
            requirement_id="REQ-002",
            title="User Login",
            description="Users should log in using email and password.",
            priority="urgent",
            acceptance_criteria=["Valid login should succeed"],
        )
        assert False, "Expected validation error"
    except ValidationError:
        assert True
