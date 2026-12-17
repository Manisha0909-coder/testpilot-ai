
from app.services.dataset_loader import load_evaluation_dataset


def test_load_evaluation_dataset():
    requirements = load_evaluation_dataset()

    assert len(requirements) == 3

    assert requirements[0].requirement_id == "REQ-LOGIN-001"
    assert requirements[1].requirement_id == "REQ-REGISTER-001"
    assert requirements[2].requirement_id == "REQ-RESET-001"

    for requirement in requirements:
        assert requirement.title
        assert requirement.description
        assert requirement.acceptance_criteria


def test_dataset_contains_expected_acceptance_criteria():
    requirements = load_evaluation_dataset()

    login_requirement = requirements[0]

    assert len(login_requirement.acceptance_criteria) == 4
    assert login_requirement.priority.value == "high"

