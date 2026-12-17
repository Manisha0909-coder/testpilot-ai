import json
from pathlib import Path
import re

from app.schemas.requirement import Requirement
from app.services.workflow import run_testpilot


def main():
    print("\n===================================")
    print("       TESTPILOT AI")
    print(" Agentic Software Quality Platform")
    print("===================================\n")

    requirement_id = input("Enter Requirement ID: ")
    title = input("Enter Requirement Title: ")
    description = input("Enter Requirement Description: ")

    print("\nEnter acceptance criteria.")
    print("Type 'done' when finished.\n")

    acceptance_criteria = []

    while True:
        criterion = input("Acceptance Criterion: ")

        if criterion.strip().lower() == "done":
            break

        if criterion.strip():
            acceptance_criteria.append(criterion.strip())

    try:
        requirement = Requirement(
            requirement_id=requirement_id,
            title=title,
            description=description,
            acceptance_criteria=acceptance_criteria,
        )

        print("\nAnalyzing requirement and generating test cases...")

        result = run_testpilot(requirement)
        # Create output directory
        output_dir = Path("outputs")
        output_dir.mkdir(parents=True, exist_ok=True)

        # Create a safe filename using the requirement ID
        safe_id = re.sub(r"[^A-Za-z0-9_.-]", "_", requirement.requirement_id)
        output_file = output_dir / f"{safe_id}_test_results.json"

        # Save complete workflow result
        output_file.write_text(
            json.dumps(result, indent=4, ensure_ascii=False),
            encoding="utf-8",
        )

        print(f"\nJSON results saved to: {output_file}")

        print("\n========== TESTPILOT AI JSON OUTPUT ==========\n")

        print(json.dumps(result, indent=4))

        print("\nTestPilot AI execution completed.")

    except Exception as error:
        print(f"\nTestPilot AI encountered an error: {error}")


if __name__ == "__main__":
    main()