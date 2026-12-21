import math


def safe_divide(numerator, denominator):
    """
    Safely divide two numeric values.

    Returns None when either input is missing, invalid,
    non-finite, or when the denominator is zero.
    """

    if numerator is None or denominator is None:
        return None

    try:
        numerator = float(numerator)
        denominator = float(denominator)

        if not math.isfinite(numerator):
            return None

        if not math.isfinite(denominator):
            return None

        if denominator == 0:
            return None

        return numerator / denominator

    except (TypeError, ValueError, OverflowError):
        return None


def calculate_kpis(data):
    """
    Calculate financial KPIs from validated financial metrics.

    All ratios are returned as decimal values rounded to
    four decimal places.

    Missing inputs are not silently treated as zero.
    """

    revenue = data.get("revenue_from_operations")
    net_profit = data.get("profit_for_the_year")

    total_assets = data.get("total_assets")
    total_equity = data.get("total_equity")

    current_assets = data.get("total_current_assets")
    current_liabilities = data.get("total_current_liabilities")

    cash = data.get("cash_and_cash_equivalents")

    receivables = data.get(
        "trade_receivables_billed_current"
    )

    operating_cash_flow = data.get(
        "net_cash_from_operating_activities"
    )

    # Quick ratio requires both cash and receivables.
    # Do not assume a missing metric is zero.
    quick_assets = None

    if cash is not None and receivables is not None:
        try:
            quick_assets = float(cash) + float(receivables)
        except (TypeError, ValueError, OverflowError):
            quick_assets = None

    kpis = {
        "net_profit_margin": safe_divide(
            net_profit,
            revenue
        ),

        "return_on_assets": safe_divide(
            net_profit,
            total_assets
        ),

        "return_on_equity": safe_divide(
            net_profit,
            total_equity
        ),

        "current_ratio": safe_divide(
            current_assets,
            current_liabilities
        ),

        "quick_ratio": safe_divide(
            quick_assets,
            current_liabilities
        ),

        "asset_turnover": safe_divide(
            revenue,
            total_assets
        ),

        "operating_cash_flow_to_net_income": safe_divide(
            operating_cash_flow,
            net_profit
        ),

        "cash_to_current_liabilities": safe_divide(
            cash,
            current_liabilities
        )
    }

    return {
        key: round(value, 4) if value is not None else None
        for key, value in kpis.items()
    }
