
from app.schemas.requirement import Requirement
from app.services.requirement_analyzer import analyze_requirement


def test_analyze_login_requirement():
    requirement = Requirement(
        requirement_id="REQ-001",
        title="User Login",
        description=(
            "Users should be able to log in using a registered "
            "email and valid password. Invalid credentials should "
            "display an error message."
        ),
        acceptance_criteria=[
            "Valid credentials should allow login.",
            "Invalid credentials should display an error.",
        ],
    )

    result = analyze_requirement(requirement)

    assert result["requirement_id"] == "REQ-001"
    assert "log in" in result["actions"]
    assert "valid" in result["conditions"]
    assert "invalid" in result["conditions"]
    assert len(result["negative_behaviors"]) > 0


def test_analyze_registration_requirement():
    requirement = Requirement(
        requirement_id="REQ-002",
        title="User Registration",
        description="New users can register using a valid email address.",
        acceptance_criteria=[
            "A valid email should allow registration."
        ],
    )

    result = analyze_requirement(requirement)

    assert "register" in result["actions"]
    assert "valid" in result["conditions"]


def test_analyzer_reads_acceptance_criteria():
    requirement = Requirement(
        requirement_id="REQ-003",
        title="Account Login",
        description="Users should be able to access their accounts.",
        acceptance_criteria=[
            "Invalid passwords should display an error.",
            "Empty email should show a validation message.",
        ],
    )

    result = analyze_requirement(requirement)

    assert "invalid" in result["conditions"]
    assert "empty" in result["conditions"]
    assert len(result["acceptance_criteria_analysis"]) == 2


def test_acceptance_criteria_classification():
    requirement = Requirement(
        requirement_id="REQ-004",
        title="Login Validation",
        description="Users can log in to their accounts.",
        acceptance_criteria=[
            "Valid credentials should allow login.",
            "Invalid credentials should display an error.",
            "Login attempts should be recorded.",
        ],
    )

    result = analyze_requirement(requirement)

    classifications = [
        item["category"]
        for item in result["acceptance_criteria_analysis"]
    ]

    assert classifications == [
        "positive",
        "negative",
        "unspecified",
    ]
