from typing import Any

from pydantic import BaseModel

from app.schemas.test_case import TestCase


class TestPilotResponse(BaseModel):
    requirement_id: str

    requirement_analysis: dict[str, Any]

    generated_test_cases: list[TestCase]

    evaluation_report: dict[str, Any]
    
    error: str | None = None