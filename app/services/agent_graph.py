
from langgraph.graph import StateGraph, START, END

from app.services.agent_state import TestPilotState
from app.services.agent_nodes import (
    analyze_requirement_node,
    generate_test_cases_node,
    evaluate_test_cases_node,
)

def route_after_generation(state: TestPilotState) -> str:
    """
    Decide the next step based on test-case generation status.
    """

    if state.get("error"):
        return "failed"

    return "evaluate"

def build_testpilot_graph():
    """
    Build and compile the TestPilot AI LangGraph workflow.
    """

    graph = StateGraph(TestPilotState)

    # Register workflow nodes.
    graph.add_node("analyze_requirement", analyze_requirement_node)
    graph.add_node("generate_test_cases", generate_test_cases_node)
    graph.add_node("evaluate_test_cases", evaluate_test_cases_node)

    # Define execution order.
    graph.add_edge(START, "analyze_requirement")
    graph.add_edge("analyze_requirement", "generate_test_cases")
    graph.add_conditional_edges(
            "generate_test_cases",
            route_after_generation,
            {
                "evaluate": "evaluate_test_cases",
                "failed": END,
            },
        ) 
    graph.add_edge("evaluate_test_cases", END)

    return graph.compile()
