from src.agents.router_agent import route_question
from src.agents.sql_agent import fetch_financial_values
from src.agents.analytics_agent import run_financial_analysis
from src.agents.rag_agent import run_narrative_research
from src.agents.validation_agent import validate_results
from src.agents.response_agent import build_final_response

def router_node(state):
    routed = route_question(state["question"])
    return {
        **routed,
        "agents_executed": []
    }

def sql_node(state):
    result = fetch_financial_values(state.get("ticker"), state.get("financial_years"))
    return {"sql_result": result, "agents_executed": state.get("agents_executed", []) + ["sql"]}

def analytics_node(state):
    result = run_financial_analysis(state.get("ticker"), state.get("financial_years"))
    return {"analytics_result": result, "agents_executed": state.get("agents_executed", []) + ["analytics"]}

def rag_node(state):
    years = state.get("financial_years") or []
    result = run_narrative_research(
        state["question"],
        ticker=state.get("ticker"),
        financial_year=years[0] if len(years) == 1 else None
    )
    return {"rag_result": result, "agents_executed": state.get("agents_executed", []) + ["rag"]}

def validation_node(state):
    return validate_results(state)

def response_node(state):
    return {"final_response": build_final_response(state)}
