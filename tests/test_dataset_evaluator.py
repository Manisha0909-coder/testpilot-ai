import json

from app.services.dataset_evaluator import (
    evaluate_dataset_results,
    save_consolidated_report,
    run_dataset_evaluation,
)

def test_dataset_evaluation_combines_reports(tmp_path, monkeypatch):
    reports = [
        {
            "requirement_id": "REQ-LOGIN-001",
            "summary": {
                "total_test_cases": 10,
                "requirement_coverage": 100.0,
                "average_completeness": 90.0,
                "duplicate_rate": 2.22,
            },
            "coverage": {
                "total_acceptance_criteria": 4,
                "covered_criteria": 4,
            },
            "duplicates": {
                "compared_pairs": 45,
                "duplicate_pairs": 1,
            },
        },
        {
            "requirement_id": "REQ-REGISTER-001",
            "summary": {
                "total_test_cases": 8,
                "requirement_coverage": 100.0,
                "average_completeness": 100.0,
                "duplicate_rate": 0.0,
            },
            "coverage": {
                "total_acceptance_criteria": 4,
                "covered_criteria": 4,
            },
            "duplicates": {
                "compared_pairs": 28,
                "duplicate_pairs": 0,
            },
        },
        {
            "requirement_id": "REQ-RESET-001",
            "summary": {
                "total_test_cases": 8,
                "requirement_coverage": 100.0,
                "average_completeness": 100.0,
                "duplicate_rate": 0.0,
            },
            "coverage": {
                "total_acceptance_criteria": 4,
                "covered_criteria": 4,
            },
            "duplicates": {
                "compared_pairs": 28,
                "duplicate_pairs": 0,
            },
        },
    ]

    filenames = [
        "login_baseline.json",
        "registration_baseline.json",
        "password_reset_improved.json",
    ]

    output_dir = tmp_path / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)

    for filename, report in zip(filenames, reports):
        file_path = output_dir / filename

        file_path.write_text(
            json.dumps([
                {
                    "status": "success",
                    "result": {
                        "evaluation_report": report,
                    },
                }
            ]),
            encoding="utf-8",
        )

    import app.services.dataset_evaluator as evaluator

    monkeypatch.setattr(
        evaluator.Path,
        "resolve",
        lambda self: tmp_path / "app" / "services" / "dataset_evaluator.py",
    )

    result = evaluate_dataset_results()

    assert result["total_requirements"] == 3
    assert result["total_test_cases"] == 26
    assert result["requirement_coverage"] == 100.0
    assert result["average_completeness"] == 96.15
    assert result["duplicate_rate"] == 0.99


def test_save_consolidated_report(tmp_path, monkeypatch):
    import app.services.dataset_evaluator as evaluator

    monkeypatch.setattr(
        evaluator.Path,
        "resolve",
        lambda self: tmp_path / "app" / "services" / "dataset_evaluator.py",
    )

    report = {
        "total_requirements": 3,
        "total_test_cases": 26,
        "requirement_coverage": 100.0,
        "average_completeness": 96.15,
        "duplicate_rate": 0.99,
    }

    report_path = save_consolidated_report(report)

    assert report_path.exists()
    assert report_path.name == "consolidated_evaluation_report.json"

    import json

    saved_report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert saved_report == report


def test_run_dataset_evaluation(tmp_path, monkeypatch):
    import app.services.dataset_evaluator as evaluator

    expected_report = {
        "total_requirements": 3,
        "total_test_cases": 26,
        "requirement_coverage": 100.0,
        "average_completeness": 96.15,
        "duplicate_rate": 0.99,
    }

    monkeypatch.setattr(
        evaluator,
        "evaluate_dataset_results",
        lambda: expected_report,
    )

    monkeypatch.setattr(
        evaluator.Path,
        "resolve",
        lambda self: tmp_path / "app" / "services" / "dataset_evaluator.py",
    )

    result = run_dataset_evaluation()

    assert result == expected_report

    report_path = (
        tmp_path / "outputs" / "consolidated_evaluation_report.json"
    )

    assert report_path.exists()
