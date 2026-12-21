import pytest

from src.analytics.financial_calculator import (
    safe_divide,
    calculate_kpis
)


def test_safe_divide_normal_values():
    assert safe_divide(100, 20) == 5


def test_safe_divide_zero_denominator():
    assert safe_divide(100, 0) is None


def test_safe_divide_missing_values():
    assert safe_divide(None, 10) is None
    assert safe_divide(10, None) is None


def test_safe_divide_negative_values():
    assert safe_divide(-100, 20) == -5


def test_safe_divide_non_finite_values():
    assert safe_divide(float("nan"), 10) is None
    assert safe_divide(10, float("inf")) is None


def test_safe_divide_invalid_input():
    assert safe_divide("invalid", 10) is None


def test_all_kpis():
    data = {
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

    result = calculate_kpis(data)

    assert result["net_profit_margin"] == 0.2
    assert result["return_on_assets"] == 0.4
    assert result["return_on_equity"] == 0.8
    assert result["current_ratio"] == 2.0
    assert result["quick_ratio"] == 0.75
    assert result["asset_turnover"] == 2.0
    assert result["operating_cash_flow_to_net_income"] == 0.6
    assert result["cash_to_current_liabilities"] == 0.5


def test_missing_financial_data():
    result = calculate_kpis({})

    assert result["net_profit_margin"] is None
    assert result["return_on_assets"] is None
    assert result["return_on_equity"] is None
    assert result["current_ratio"] is None
    assert result["quick_ratio"] is None


def test_quick_ratio_does_not_assume_missing_receivables_are_zero():
    data = {
        "cash_and_cash_equivalents": 100,
        "total_current_liabilities": 200
    }

    result = calculate_kpis(data)

    assert result["quick_ratio"] is None


def test_zero_current_liabilities():
    data = {
        "total_current_assets": 500,
        "total_current_liabilities": 0,
        "cash_and_cash_equivalents": 100,
        "trade_receivables_billed_current": 50
    }

    result = calculate_kpis(data)

    assert result["current_ratio"] is None
    assert result["quick_ratio"] is None


def test_negative_profit():
    data = {
        "revenue_from_operations": 1000,
        "profit_for_the_year": -100
    }

    result = calculate_kpis(data)

    assert result["net_profit_margin"] == -0.1
