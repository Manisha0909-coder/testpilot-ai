
import pytest

from unittest.mock import MagicMock, patch

from app.schemas.requirement import Requirement
from app.services.test_case_generator import generate_test_cases


@pytest.fixture
def sample_requirement():
    return Requirement(
        requirement_id="REQ-LOGIN-001",
        title="User Login",
        description=(
            "A registered user should log in using "
            "a valid email and password."
        ),
        acceptance_criteria=[
            "User should log in successfully with valid credentials.",
            "System should reject invalid credentials.",
        ],
    )


def create_mock_response(content, usage=None):
    response = MagicMock()
    response.choices[0].message.content = content
    response.choices[0].finish_reason = "stop"
    response.usage = usage
    return response


@patch("app.services.test_case_generator.create_openrouter_client")
def test_generate_valid_test_cases(
    mock_create_client,
    sample_requirement,
):
    mock_client = MagicMock()
    mock_create_client.return_value = mock_client

    mock_client.chat.send.return_value = create_mock_response(
        """
        [
            {
                "test_case_id": "TC-001",
                "requirement_id": "REQ-LOGIN-001",
                "title": "Login with valid credentials",
                "scenario": "Verify successful login with valid credentials.",
                "test_type": "positive",
                "priority": "high",
                "preconditions": ["User is registered"],
                "steps": ["Enter valid email", "Enter password", "Click login"],
                "test_data": {
                    "email": "user@example.com",
                    "password": "ValidPass123"
                },
                "expected_result": "User should reach the dashboard.",
                "automation_candidate": true
            }
        ]
        """
    )

    result = generate_test_cases(sample_requirement)

    assert len(result) == 1
    assert result[0].test_case_id == "TC-001"
    assert result[0].test_type.value == "positive"
    assert mock_client.chat.send.call_count == 1


@patch("app.services.test_case_generator.create_openrouter_client")
def test_invalid_json_response(
    mock_create_client,
    sample_requirement,
):
    mock_client = MagicMock()
    mock_create_client.return_value = mock_client

    mock_client.chat.send.return_value = create_mock_response(
        "This is not valid JSON"
    )

    with pytest.raises(ValueError, match="invalid JSON"):
        generate_test_cases(sample_requirement)


@patch("app.services.test_case_generator.create_openrouter_client")
def test_invalid_test_case_structure(
    mock_create_client,
    sample_requirement,
):
    mock_client = MagicMock()
    mock_create_client.return_value = mock_client

    mock_client.chat.send.return_value = create_mock_response(
        """
        [
            {
                "test_case_id": "TC-001",
                "requirement_id": "REQ-LOGIN-001",
                "title": "Bad",
                "scenario": "Invalid test scenario",
                "test_type": "unknown",
                "steps": [],
                "expected_result": "Invalid result"
            }
        ]
        """
    )

    with pytest.raises(ValueError, match="failed validation"):
        generate_test_cases(sample_requirement)


@patch("app.services.test_case_generator.create_openrouter_client")
def test_duplicate_test_case_ids(
    mock_create_client,
    sample_requirement,
):
    mock_client = MagicMock()
    mock_create_client.return_value = mock_client

    test_case = {
        "test_case_id": "TC-001",
        "requirement_id": "REQ-LOGIN-001",
        "title": "Login with valid credentials",
        "scenario": "Verify successful login with valid credentials.",
        "test_type": "positive",
        "priority": "high",
        "steps": ["Enter credentials", "Click login"],
        "expected_result": "User should reach the dashboard.",
    }

    import json

    mock_client.chat.send.return_value = create_mock_response(
        json.dumps([test_case, test_case])
    )

    with pytest.raises(ValueError, match="duplicate test case IDs"):
        generate_test_cases(sample_requirement)

@patch("app.services.test_case_generator.logger.info")
@patch("app.services.test_case_generator.create_openrouter_client")
def test_logs_token_usage(
    mock_create_client,
    mock_logger_info,
    sample_requirement,
):
    mock_client = MagicMock()
    mock_create_client.return_value = mock_client

    usage = MagicMock()
    usage.prompt_tokens = 100
    usage.completion_tokens = 50
    usage.total_tokens = 150

    mock_client.chat.send.return_value = create_mock_response(
        """
        [
            {
                "test_case_id": "TC-001",
                "requirement_id": "REQ-LOGIN-001",
                "title": "Login with valid credentials",
                "scenario": "Verify successful login with valid credentials.",
                "test_type": "positive",
                "priority": "high",
                "steps": ["Enter credentials", "Click login"],
                "expected_result": "User reaches the dashboard."
            }
        ]
        """,
        usage=usage,
    )

    generate_test_cases(sample_requirement)

    mock_logger_info.assert_any_call(
        "LLM token usage for requirement %s: "
        "prompt=%d, completion=%d, total=%d",
        "REQ-LOGIN-001",
        100,
        50,
        150,
    )

@patch("app.services.test_case_generator.logger.warning")
@patch("app.services.test_case_generator.create_openrouter_client")
def test_handles_missing_token_usage(
    mock_create_client,
    mock_logger_warning,
    sample_requirement,
):
    mock_client = MagicMock()
    mock_create_client.return_value = mock_client

    mock_client.chat.send.return_value = create_mock_response(
        """
        [
            {
                "test_case_id": "TC-001",
                "requirement_id": "REQ-LOGIN-001",
                "title": "Login with valid credentials",
                "scenario": "Verify successful login with valid credentials.",
                "test_type": "positive",
                "priority": "high",
                "steps": ["Enter credentials", "Click login"],
                "expected_result": "User reaches the dashboard."
            }
        ]
        """,
        usage=None,
    )

    result = generate_test_cases(sample_requirement)

    assert len(result) == 1

    mock_logger_warning.assert_called_once_with(
        "LLM token usage unavailable for requirement %s",
        "REQ-LOGIN-001",
    )


@patch("app.services.test_case_generator.create_openrouter_client")
def test_retries_when_initial_validation_fails(
    mock_create_client,
    sample_requirement,
):
    mock_client = MagicMock()
    mock_create_client.return_value = mock_client

    invalid_response = create_mock_response(
        """
        [
            {
                "test_case_id": "TC-001",
                "requirement_id": "REQ-LOGIN-001",
                "title": "Invalid login case",
                "scenario": "Invalid scenario",
                "test_type": "unknown",
                "steps": [],
                "expected_result": "Invalid result"
            }
        ]
        """
    )

    valid_response = create_mock_response(
        """
        [
            {
                "test_case_id": "TC-001",
                "requirement_id": "REQ-LOGIN-001",
                "title": "Login with valid credentials",
                "scenario": "Verify successful login with valid credentials.",
                "test_type": "positive",
                "priority": "high",
                "preconditions": ["User is registered"],
                "steps": ["Enter credentials", "Click login"],
                "test_data": {"email": "user@example.com"},
                "expected_result": "User reaches the dashboard.",
                "automation_candidate": true
            }
        ]
        """
    )

    mock_client.chat.send.side_effect = [
        invalid_response,
        valid_response,
    ]

    result = generate_test_cases(sample_requirement)

    assert len(result) == 1
    assert result[0].test_case_id == "TC-001"
    assert mock_client.chat.send.call_count == 2


@patch("app.services.test_case_generator.create_openrouter_client")
def test_raises_error_when_retry_validation_fails(
    mock_create_client,
    sample_requirement,
):
    mock_client = MagicMock()
    mock_create_client.return_value = mock_client

    invalid_response = create_mock_response(
        """
        [
            {
                "test_case_id": "TC-001",
                "requirement_id": "REQ-LOGIN-001",
                "title": "Invalid login case",
                "scenario": "Invalid scenario",
                "test_type": "unknown",
                "steps": [],
                "expected_result": "Invalid result"
            }
        ]
        """
    )

    mock_client.chat.send.side_effect = [
        invalid_response,
        invalid_response,
    ]

    with pytest.raises(ValueError, match="failed after one retry"):
        generate_test_cases(sample_requirement)

    assert mock_client.chat.send.call_count == 2
