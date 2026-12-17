
import json
from pathlib import Path

from app.schemas.requirement import Requirement


def load_evaluation_dataset() -> list[Requirement]:
    """Load and validate requirements from the evaluation dataset."""

    dataset_path = (
        Path(__file__).resolve().parents[2]
        / "data"
        / "evaluation"
        / "requirements.json"
    )

    with dataset_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    requirements = [
        Requirement.model_validate(item)
        for item in data
    ]

    return requirements
