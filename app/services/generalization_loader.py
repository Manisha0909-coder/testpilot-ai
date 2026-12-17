import json
from pathlib import Path

from app.schemas.requirement import Requirement


def load_generalization_dataset() -> list[Requirement]:
    """Load and validate unseen requirements for generalization testing."""

    dataset_path = (
        Path(__file__).resolve().parents[2]
        / "data"
        / "evaluation"
        / "generalization_requirements.json"
    )

    with dataset_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    requirements = [
        Requirement.model_validate(item)
        for item in data
    ]

    return requirements
