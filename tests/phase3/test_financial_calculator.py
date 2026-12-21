from src.analytics.financial_calculator import (
    calculate_kpis,
    safe_divide
)


def test_safe_divide():

    assert safe_divide(100, 20) == 5

    assert safe_divide(100, 0) is None


def test_net_profit_margin():

    data = {
        "revenue_from_operations": 1000,
        "profit_for_the_year": 200
    }

    result = calculate_kpis(data)

    assert result["net_profit_margin"] == 0.2


def test_return_on_equity():

    data = {
        "profit_for_the_year": 200,
        "total_equity": 1000
    }

    result = calculate_kpis(data)

    assert result["return_on_equity"] == 0.2


def test_missing_values():

    result = calculate_kpis({})

    assert result["net_profit_margin"] is None

    assert result["return_on_assets"] is None


def test_current_ratio():

    data = {
        "total_current_assets": 500,
        "total_current_liabilities": 250
    }

    result = calculate_kpis(data)

    assert result["current_ratio"] == 2.0
