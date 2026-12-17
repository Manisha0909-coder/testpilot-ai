
from app.services.agent_state import TestPilotState
from app.services.requirement_analyzer import analyze_requirement
from app.services.test_case_generator import generate_test_cases
from app.services.evaluation_report import generate_evaluation_report
from app.services.logger import setup_logger

logger = setup_logger()

def analyze_requirement_node(state: TestPilotState) -> dict:
    """
    LangGraph node that analyzes the software requirement.
    """

    requirement = state["requirement"]

    logger.info(
        "Starting requirement analysis for %s",
        requirement.requirement_id,
    )

    analysis = analyze_requirement(requirement)

    logger.info(
        "Requirement analysis completed for %s",
        requirement.requirement_id,
    )

    return {
        "requirement_analysis": analysis
    }


def generate_test_cases_node(state: TestPilotState) -> dict:
    """
    LangGraph node that generates test cases using the LLM.
    Captures generation failures in shared state.
    """

    requirement = state["requirement"]

    logger.info(
        "Starting test-case generation for %s",
        requirement.requirement_id,
    )

    try:
        test_cases = generate_test_cases(requirement)

        logger.info(
            "Successfully generated %d test cases for %s",
            len(test_cases),
            requirement.requirement_id,
        )

        return {
            "generated_test_cases": test_cases,
            "error": None,
        }

    except Exception:
        logger.exception(
            "Test-case generation failed for %s",
            requirement.requirement_id,
        )

        return {
            "generated_test_cases": [],
            "error": "Test-case generation failed. Check application logs.",
        }


def evaluate_test_cases_node(state: TestPilotState) -> dict:
    """
    LangGraph node that evaluates generated test cases.
    """

    requirement = state["requirement"]
    test_cases = state["generated_test_cases"]

    logger.info(
        "Starting test-case evaluation for %s",
        requirement.requirement_id,
    )

    evaluation_report = generate_evaluation_report(
        requirement,
        test_cases,
    )

    logger.info(
        "Test-case evaluation completed for %s",
        requirement.requirement_id,
    )

    return {
        "evaluation_report": evaluation_report
    }