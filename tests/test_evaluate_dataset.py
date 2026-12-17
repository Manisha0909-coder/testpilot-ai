
from unittest.mock import patch

from scripts.evaluate_dataset import evaluate_dataset


@patch("scripts.evaluate_dataset.run_testpilot")
@patch("scripts.evaluate_dataset.load_evaluation_dataset")
def test_evaluate_dataset(mock_loader, mock_workflow, tmp_path, monkeypatch):
    from app.schemas.requirement import Requirement

    requirements = [
        Requirement(
            requirement_id="REQ-TEST-001",
            title="Test Login",
            description="A user should be able to log in.",
            acceptance_criteria=["User logs in successfully."],
        ),
        Requirement(
            requirement_id="REQ-TEST-002",
            title="Test Registration",
            description="A new user should be able to register.",
            acceptance_criteria=["User registers successfully."],
        ),
    ]

    mock_loader.return_value = requirements

    mock_workflow.side_effect = [
        {"requirement_id": "REQ-TEST-001"},
        {"requirement_id": "REQ-TEST-002"},
    ]

    monkeypatch.chdir(tmp_path)

    evaluate_dataset()

    report_file = tmp_path / "outputs" / "dataset_evaluation_report.json"

    assert report_file.exists()
    assert mock_workflow.call_count == 2


@patch("scripts.evaluate_dataset.run_testpilot")
@patch("scripts.evaluate_dataset.load_evaluation_dataset")
def test_evaluate_dataset_continues_after_failure(
    mock_loader, mock_workflow, tmp_path, monkeypatch
):
    from app.schemas.requirement import Requirement

    requirements = [
        Requirement(
            requirement_id="REQ-TEST-001",
            title="Test Login",
            description="A user should be able to log in.",
            acceptance_criteria=["User logs in successfully."],
        ),
        Requirement(
            requirement_id="REQ-TEST-002",
            title="Test Registration",
            description="A new user should be able to register.",
            acceptance_criteria=["User registers successfully."],
        ),
    ]

    mock_loader.return_value = requirements

    mock_workflow.side_effect = [
        ValueError("Simulated LLM failure"),
        {"requirement_id": "REQ-TEST-002"},
    ]

    monkeypatch.chdir(tmp_path)

    evaluate_dataset()

    import json

    report_file = tmp_path / "outputs" / "dataset_evaluation_report.json"
    report = json.loads(report_file.read_text(encoding="utf-8"))

    assert len(report) == 2
    assert report[0]["status"] == "failed"
    assert report[1]["status"] == "success"
    assert mock_workflow.call_count == 2


@patch("scripts.evaluate_dataset.run_testpilot")
@patch("scripts.evaluate_dataset.load_evaluation_dataset")
def test_evaluate_dataset_processes_only_login_requirement(
    mock_loader, mock_workflow, tmp_path, monkeypatch
):
    from app.schemas.requirement import Requirement

    requirements = [
        Requirement(
            requirement_id="REQ-LOGIN-001",
            title="User Login",
            description="A registered user should be able to log in.",
            acceptance_criteria=["User logs in successfully."],
        ),
        Requirement(
            requirement_id="REQ-REGISTER-001",
            title="User Registration",
            description="A new user should be able to register.",
            acceptance_criteria=["User registers successfully."],
        ),
    ]

    mock_loader.return_value = requirements
    mock_workflow.return_value = {"status": "completed"}

    monkeypatch.chdir(tmp_path)

    evaluate_dataset("REQ-LOGIN-001")

    assert mock_workflow.call_count == 1
    assert (
        mock_workflow.call_args.args[0].requirement_id
        == "REQ-LOGIN-001"
    )
