from src.agents.router_agent import route_question

def test_numeric_question_routes_to_sql_and_analytics():
    result = route_question("What was TCS revenue in FY2024-25?")
    assert "sql" in result["agents_to_run"]
    assert "analytics" in result["agents_to_run"]
    assert result["ticker"] == "TCS"

def test_narrative_question_routes_to_rag():
    result = route_question("Explain TCS artificial intelligence initiatives")
    assert result["agents_to_run"] == ["rag"]

def test_mixed_question_routes_to_all_required_agents():
    result = route_question("Compare TCS revenue in FY2023-24 and FY2024-25 and explain AI initiatives")
    assert result["agents_to_run"] == ["sql", "analytics", "rag"]
