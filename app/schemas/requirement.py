
from enum import Enum

from pydantic import BaseModel, Field


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Requirement(BaseModel):
    requirement_id: str = Field(
        description="Unique identifier for the requirement"
    )

    title: str = Field(
        min_length=3,
        description="Short title of the requirement"
    )

    description: str = Field(
        min_length=10,
        description="Detailed software requirement or user story"
    )

    priority: Priority = Field(
        default=Priority.MEDIUM,
        description="Business priority of the requirement"
    )

    acceptance_criteria: list[str] = Field(
        min_length=1,
        description="Conditions that must be satisfied"
    )
