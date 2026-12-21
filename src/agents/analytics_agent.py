from src.analytics.database_analytics import get_company_financials
from src.analytics.financial_calculator import calculate_kpis

def run_financial_analysis(ticker: str | None, financial_years: list[str] | None = None) -> dict:
    if not ticker:
        return {"status": "needs_company", "results": {}, "message": "Specify a company ticker to calculate financial metrics."}

    years = financial_years or []
    if not years:
        return {"status": "needs_year", "results": {}, "message": "Specify a financial year, for example FY2024-25."}

    results = {}
    for year in years:
        try:
            raw = get_company_financials(ticker.upper(), year)
            if not raw:
                results[year] = {"status": "no_data", "message": "No verified financial data found."}
                continue
            results[year] = {
                "status": "success",
                "input_metrics": raw,
                "kpis": calculate_kpis(raw)
            }

        except Exception as exc:
            results[year] = {"status": "error", "message": str(exc)}

    growth = {}
    if len(years) >= 2:
        first_year, second_year = years[0], years[1]
        first = results.get(first_year, {})
        second = results.get(second_year, {})
        a = first.get("input_metrics", {}).get("revenue_from_operations")
        b = second.get("input_metrics", {}).get("revenue_from_operations")
        if a is not None and b is not None and a != 0:
            growth = {
                "metric": "revenue_from_operations",
                "from_year": first_year,
                "to_year": second_year,
                "from_value": a,
                "to_value": b,
                "growth_percent": round(((b - a) / abs(a)) * 100, 4)
            }

    any_success = any(item.get("status") == "success" for item in results.values())
    return {
        "status": "success" if any_success else "no_data",
        "ticker": ticker.upper(),
        "results_by_year": results,
        "revenue_growth": growth or None
    }
