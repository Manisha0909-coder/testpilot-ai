
import json
from pathlib import Path

from app.services.dataset_loader import load_evaluation_dataset
from app.services.workflow import run_testpilot


def evaluate_dataset(requirement_id: str = None) -> list[dict]:
    """Evaluate requirements from the dataset and save the results."""

    requirements = load_evaluation_dataset()

    if requirement_id:
        requirements = [
            requirement
            for requirement in requirements
            if requirement.requirement_id == requirement_id
        ]

    results = []

    for requirement in requirements:
        try:
            result = run_testpilot(requirement)

            results.append({
                "status": "success",
                "requirement_id": requirement.requirement_id,
                "result": result,
            })

        except Exception as error:
            results.append({
                "status": "failed",
                "requirement_id": requirement.requirement_id,
                "error": str(error),
            })

    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)

    report_path = output_dir / "dataset_evaluation_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print(f"Dataset evaluation report saved to: {report_path}")

    return results


if __name__ == "__main__":
    evaluate_dataset()
