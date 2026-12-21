from langgraph.graph import StateGraph, START, END
from src.graph.state import FinancialCopilotState
from src.graph.nodes import (
    router_node, sql_node, analytics_node, rag_node,
    validation_node, response_node
)

def _after_router(state):
    agents = state.get("agents_to_run", [])
    # Route through all required tools in a deterministic sequence.
    if "sql" in agents:
        return "sql"
    if "analytics" in agents:
        return "analytics"
    if "rag" in agents:
        return "rag"
    return "validate"

def _after_sql(state):
    agents = state.get("agents_to_run", [])
    if "analytics" in agents:
        return "analytics"
    if "rag" in agents:
        return "rag"
    return "validate"

def _after_analytics(state):
    return "rag" if "rag" in state.get("agents_to_run", []) else "validate"

def create_workflow():
    graph = StateGraph(FinancialCopilotState)
    graph.add_node("router", router_node)
    graph.add_node("sql", sql_node)
    graph.add_node("analytics", analytics_node)
    graph.add_node("rag", rag_node)
    graph.add_node("validate", validation_node)
    graph.add_node("respond", response_node)

    graph.add_edge(START, "router")
    graph.add_conditional_edges("router", _after_router, {
        "sql": "sql", "analytics": "analytics", "rag": "rag", "validate": "validate"
    })
    graph.add_conditional_edges("sql", _after_sql, {
        "analytics": "analytics", "rag": "rag", "validate": "validate"
    })
    graph.add_conditional_edges("analytics", _after_analytics, {
        "rag": "rag", "validate": "validate"
    })
    graph.add_edge("rag", "validate")
    graph.add_edge("validate", "respond")
    graph.add_edge("respond", END)
    return graph.compile()

_workflow = None

def ask_financial_copilot(question: str) -> dict:
    global _workflow
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")
    if _workflow is None:
        _workflow = create_workflow()
    result = _workflow.invoke({"question": question.strip()})
    return result.get("final_response", {
        "status": "error",
        "question": question,
        "answer": "Workflow completed without a final response."
    })

def main():
    print("=" * 78)
    print("AGENTIC FINANCIAL INTELLIGENCE COPILOT — PHASE 5")
    print("=" * 78)
    while True:
        try:
            question = input("\nAsk a financial question (or type 'exit'): ").strip()
            if question.lower() in {"exit", "quit"}:
                break
            result = ask_financial_copilot(question)
            print("\n" + result["answer"])
            print("\nAgents executed:", ", ".join(result.get("agents_executed", [])))
        except KeyboardInterrupt:
            break
        except Exception as exc:
            print(f"\nWorkflow error: {type(exc).__name__}: {exc}")

if __name__ == "__main__":
    main()
