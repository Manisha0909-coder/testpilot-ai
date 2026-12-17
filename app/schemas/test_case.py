
from enum import Enum
from typing import ClassVar

from pydantic import BaseModel, Field


class TestType(str, Enum):
    __test__ = False
    POSITIVE = "positive"
    NEGATIVE = "negative"
    BOUNDARY = "boundary"
    EDGE = "edge"


class TestCasePriority(str, Enum):
    __test__ = False
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TestCase(BaseModel):
    __test__ = False
    test_case_id: str = Field(
        description="Unique test case identifier"
    )

    requirement_id: str = Field(
        description="ID of the requirement this test case covers"
    )

    title: str = Field(
        min_length=5,
        description="Short and descriptive test case title"
    )

    scenario: str = Field(
        min_length=10,
        description="What behavior or condition is being tested"
    )

    test_type: TestType

    priority: TestCasePriority = TestCasePriority.MEDIUM

    preconditions: list[str] = Field(
        default_factory=list,
        description="Conditions that must be satisfied before execution"
    )

    steps: list[str] = Field(
        min_length=1,
        description="Ordered steps to execute the test"
    )

    test_data: dict[str, str] = Field(
        default_factory=dict,
        description="Input data required for the test"
    )

    expected_result: str = Field(
        min_length=5,
        description="Expected behavior after executing the test"
    )

    automation_candidate: bool = Field(
        default=True,
        description="Whether this test can potentially be automated"
    )
