from src.agents import analytics_agent


def test_missing_ticker():
    result = analytics_agent.run_financial_analysis(None, ["FY2024-25"])

    assert result["status"] == "needs_company"


def test_missing_year():
    result = analytics_agent.run_financial_analysis("TCS", [])

    assert result["status"] == "needs_year"


def test_successful_financial_analysis(monkeypatch):
    financial_data = {
        "revenue_from_operations": 1000,
        "profit_for_the_year": 200,
        "total_assets": 500,
        "total_equity": 250,
        "total_current_assets": 200,
        "total_current_liabilities": 100,
        "cash_and_cash_equivalents": 50,
        "trade_receivables_billed_current": 25,
        "net_cash_from_operating_activities": 120
    }

    monkeypatch.setattr(
        analytics_agent,
        "get_company_financials",
        lambda ticker, year: financial_data
    )

    result = analytics_agent.run_financial_analysis(
        "tcs",
        ["FY2024-25"]
    )

    assert result["status"] == "success"
    assert result["ticker"] == "TCS"

    year_result = result["results_by_year"]["FY2024-25"]

    assert year_result["status"] == "success"
    assert year_result["kpis"]["net_profit_margin"] == 0.2
    assert year_result["kpis"]["return_on_equity"] == 0.8


def test_no_financial_data(monkeypatch):
    monkeypatch.setattr(
        analytics_agent,
        "get_company_financials",
        lambda ticker, year: {}
    )

    result = analytics_agent.run_financial_analysis(
        "TCS",
        ["FY2024-25"]
    )

    assert result["status"] == "no_data"
    assert result["results_by_year"]["FY2024-25"]["status"] == "no_data"


def test_revenue_growth_calculation(monkeypatch):
    financial_data = {
        "FY2023-24": {"revenue_from_operations": 1000},
        "FY2024-25": {"revenue_from_operations": 1200}
    }

    monkeypatch.setattr(
        analytics_agent,
        "get_company_financials",
        lambda ticker, year: financial_data[year]
    )

    result = analytics_agent.run_financial_analysis(
        "TCS",
        ["FY2023-24", "FY2024-25"]
    )

    growth = result["revenue_growth"]

    assert growth["from_value"] == 1000
    assert growth["to_value"] == 1200
    assert growth["growth_percent"] == 20.0


def test_revenue_growth_not_calculated_with_zero_base(monkeypatch):
    financial_data = {
        "FY2023-24": {"revenue_from_operations": 0},
        "FY2024-25": {"revenue_from_operations": 1200}
    }

    monkeypatch.setattr(
        analytics_agent,
        "get_company_financials",
        lambda ticker, year: financial_data[year]
    )

    result = analytics_agent.run_financial_analysis(
        "TCS",
        ["FY2023-24", "FY2024-25"]
    )

    assert result["revenue_growth"] is None


def test_database_error_is_captured(monkeypatch):
    def raise_error(ticker, year):
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(
        analytics_agent,
        "get_company_financials",
        raise_error
    )

    result = analytics_agent.run_financial_analysis(
        "TCS",
        ["FY2024-25"]
    )

    assert result["status"] == "no_data"
    assert result["results_by_year"]["FY2024-25"]["status"] == "error"
    assert "Database unavailable" in result["results_by_year"]["FY2024-25"]["message"]
