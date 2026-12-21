from src.analytics.financial_calculator import calculate_kpis

def test_calculate_kpis_returns_expected_margin():
    values = {
        "revenue_from_operations": 1000,
        "profit_for_the_year": 100,
        "total_assets": 500,
        "total_equity": 250,
        "total_current_assets": 200,
        "total_current_liabilities": 100,
        "cash_and_cash_equivalents": 50,
        "trade_receivables_billed_current": 25,
        "inventories": 25,
        "net_cash_from_operating_activities": 120
    }
    result = calculate_kpis(values)
    assert result["net_profit_margin"] == 0.1
    assert result["return_on_assets"] == 0.2
