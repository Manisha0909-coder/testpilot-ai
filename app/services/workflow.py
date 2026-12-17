
from app.schemas.requirement import Requirement
from app.services.agent_graph import build_testpilot_graph


def run_testpilot(requirement: Requirement) -> dict:
    """
    Execute the TestPilot AI workflow using LangGraph.
    """

    graph = build_testpilot_graph()

    initial_state = {
        "requirement": requirement,
        "requirement_analysis": {},
        "generated_test_cases": [],
        "evaluation_report": {},
        "error": None,
    }

    result = graph.invoke(initial_state)

    return {
        "requirement_id": requirement.requirement_id,
        "requirement_analysis": result["requirement_analysis"],
        "generated_test_cases": [
            case.model_dump(mode="json")
            for case in result["generated_test_cases"]
        ],
        "evaluation_report": result["evaluation_report"],
        "error": result.get("error"),
    }
