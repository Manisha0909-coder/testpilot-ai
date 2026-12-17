
from typing import TypedDict, Any

from app.schemas.requirement import Requirement
from app.schemas.test_case import TestCase


class TestPilotState(TypedDict):
    """
    Shared state passed between LangGraph nodes.
    """

    requirement: Requirement
    requirement_analysis: dict[str, Any]
    generated_test_cases: list[TestCase]
    evaluation_report: dict[str, Any]
    error: str | None
