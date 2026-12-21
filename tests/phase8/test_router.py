import pytest

from src.agents.router_agent import route_question


def test_revenue_question_routes_to_sql_and_analytics():
    result = route_question(
        "What was TCS revenue in FY2024-25?"
    )

    assert result["agents_to_run"] == [
        "sql",
        "analytics"
    ]


def test_business_strategy_routes_to_rag():
    result = route_question(
        "What was TCS business strategy?"
    )

    assert result["agents_to_run"] == ["rag"]


def test_ai_initiatives_routes_to_rag():
    result = route_question(
        "Explain TCS artificial intelligence initiatives."
    )

    assert result["agents_to_run"] == ["rag"]


def test_mixed_question_routes_to_all_agents():
    result = route_question(
        "Explain TCS strategy and revenue growth."
    )

    assert result["agents_to_run"] == [
        "sql",
        "analytics",
        "rag"
    ]


def test_ticker_extraction():
    result = route_question(
        "Show INFY revenue in FY2024-25."
    )

    assert result["ticker"] == "INFY"


def test_year_extraction():
    result = route_question(
        "Compare TCS revenue in FY2023-24 and FY2024-25."
    )

    assert result["financial_years"] == [
        "FY2023-24",
        "FY2024-25"
    ]


def test_case_insensitive_ticker():
    result = route_question(
        "Explain tcs business strategy."
    )

    assert result["ticker"] == "TCS"


def test_empty_question():
    with pytest.raises(ValueError):
        route_question("")


def test_generic_question_defaults_to_rag():
    result = route_question(
        "Tell me about TCS."
    )

    assert result["agents_to_run"] == ["rag"]
