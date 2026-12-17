
from app.schemas.requirement import Requirement
from app.schemas.test_case import TestCase
from app.services.coverage_evaluator import evaluate_requirement_coverage


def create_requirement():
    return Requirement(
        requirement_id="REQ-LOGIN-001",
        title="User Login",
        description="A registered user should log in using valid credentials.",
        acceptance_criteria=[
            "User should log in successfully with valid credentials.",
            "System should reject invalid credentials.",
            "Email and password are required fields.",
        ],
    )


def create_test_cases():
    return [
        TestCase(
            test_case_id="TC-001",
            requirement_id="REQ-LOGIN-001",
            title="Valid Login",
            scenario="Verify login using valid credentials.",
            test_type="positive",
            steps=["Enter valid email", "Enter valid password", "Click login"],
            expected_result="User successfully logs in.",
        ),
        TestCase(
            test_case_id="TC-002",
            requirement_id="REQ-LOGIN-001",
            title="Invalid Password",
            scenario="Verify rejection of invalid credentials.",
            test_type="negative",
            steps=["Enter valid email", "Enter invalid password"],
            expected_result="System rejects login and displays an error.",
        ),
        TestCase(
            test_case_id="TC-003",
            requirement_id="REQ-LOGIN-001",
            title="Missing Required Fields",
            scenario="Verify email and password required validation.",
            test_type="negative",
            steps=["Leave email empty", "Leave password empty", "Click login"],
            expected_result="Required field validation messages are displayed.",
        ),
    ]


def test_all_acceptance_criteria_are_covered():
    requirement = create_requirement()
    test_cases = create_test_cases()

    result = evaluate_requirement_coverage(requirement, test_cases)

    assert result["total_acceptance_criteria"] == 3
    assert result["covered_criteria"] == 3
    assert result["uncovered_criteria"] == 0
    assert result["coverage_percentage"] == 100.0


def test_uncovered_acceptance_criterion_is_detected():
    requirement = create_requirement()

    test_cases = create_test_cases()[:1]

    result = evaluate_requirement_coverage(requirement, test_cases)

    assert result["uncovered_criteria"] > 0
    assert result["coverage_percentage"] < 100.0


def test_coverage_percentage_is_calculated_correctly():
    requirement = create_requirement()

    test_cases = create_test_cases()[:1]

    result = evaluate_requirement_coverage(requirement, test_cases)

    assert result["coverage_percentage"] == round(
        result["covered_criteria"] / 3 * 100, 2
    )


def test_other_requirement_test_cases_are_ignored():
    requirement = create_requirement()

    unrelated_case = TestCase(
        test_case_id="TC-OTHER-001",
        requirement_id="REQ-OTHER-001",
        title="Valid Login",
        scenario="Verify login using valid credentials.",
        test_type="positive",
        steps=["Enter valid credentials"],
        expected_result="User successfully logs in.",
    )

    result = evaluate_requirement_coverage(
        requirement,
        [unrelated_case],
    )

    assert result["covered_criteria"] == 0
    assert result["coverage_percentage"] == 0.0


def test_negative_test_case_does_not_cover_positive_criterion():
    requirement = Requirement(
        requirement_id="REQ-LOGIN-002",
        title="Successful Login",
        description="A registered user should log in successfully.",
        acceptance_criteria=[
            "User should log in successfully with valid credentials.",
        ],
    )

    negative_case = TestCase(
        test_case_id="TC-NEG-001",
        requirement_id="REQ-LOGIN-002",
        title="Invalid Password Login",
        scenario="Verify login fails with an invalid password.",
        test_type="negative",
        steps=["Enter valid email", "Enter invalid password"],
        expected_result="System rejects login and displays an error.",
    )

    result = evaluate_requirement_coverage(
        requirement,
        [negative_case],
    )

    assert result["covered_criteria"] == 0
    assert result["uncovered_criteria"] == 1
    assert result["coverage_percentage"] == 0.0


def test_positive_criterion_is_not_linked_to_negative_test_case():
    requirement = create_requirement()
    test_cases = create_test_cases()

    result = evaluate_requirement_coverage(requirement, test_cases)

    positive_criterion = result["criteria_results"][0]

    assert positive_criterion["covered_by"] == ["TC-001"]

def test_category_filtering_is_recognized_with_different_wording():
    requirement = Requirement(
        requirement_id="REQ-SEARCH-001",
        title="Product Search",
        description="Users can search and filter products.",
        acceptance_criteria=[
            "System should allow users to filter search results by product category."
        ],
    )

    test_case = TestCase(
        test_case_id="TC-SEARCH-001",
        requirement_id="REQ-SEARCH-001",
        title="Filter products by category",
        scenario="User applies a category filter to narrow down search results.",
        test_type="positive",
        steps=[
            "Perform a product search",
            "Select a product category",
        ],
        expected_result=(
            "System displays only products belonging to the selected category."
        ),
    )

    result = evaluate_requirement_coverage(
        requirement,
        [test_case],
    )

    assert result["covered_criteria"] == 1
    assert result["coverage_percentage"] == 100.0


def test_unrelated_test_case_is_not_linked_to_no_match_criterion():
    requirement = Requirement(
        requirement_id="REQ-SEARCH-002",
        title="Product Search",
        description="Users can search products.",
        acceptance_criteria=[
            "System should display a helpful message when no products match the search keyword."
        ],
    )

    unrelated_case = TestCase(
        test_case_id="TC-SEARCH-002",
        requirement_id="REQ-SEARCH-002",
        title="Search with valid keyword",
        scenario="User searches for a product that exists in the catalog.",
        test_type="positive",
        steps=[
            "Enter a valid product keyword",
            "Submit the search query",
        ],
        expected_result=(
            "System displays matching products from the catalog."
        ),
    )

    result = evaluate_requirement_coverage(
        requirement,
        [unrelated_case],
    )

    criterion = result["criteria_results"][0]

    assert criterion["covered"] is False
    assert criterion["covered_by"] == []
    assert result["coverage_percentage"] == 0.0

def test_no_match_case_is_not_linked_to_relevant_products_criterion():
    requirement = Requirement(
        requirement_id="REQ-SEARCH-003",
        title="Product Search",
        description="Users can search products.",
        acceptance_criteria=[
            "System should display relevant products matching the search keyword."
        ],
    )

    no_match_case = TestCase(
        test_case_id="TC-SEARCH-003",
        requirement_id="REQ-SEARCH-003",
        title="Search with no matching products",
        scenario="User enters a keyword that has no matching products.",
        test_type="positive",
        steps=[
            "Enter a keyword with no matching products",
            "Submit the search query",
        ],
        expected_result=(
            "System displays a helpful message indicating "
            "no products match the search keyword."
        ),
    )

    result = evaluate_requirement_coverage(
        requirement,
        [no_match_case],
    )

    criterion = result["criteria_results"][0]

    assert criterion["covered"] is False
    assert criterion["covered_by"] == []
    assert result["coverage_percentage"] == 0.0