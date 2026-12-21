from unittest.mock import MagicMock
from src.agents import sql_agent


def setup_mock_db(monkeypatch, rows):
    connection = MagicMock()
    connection.execute.return_value.mappings.return_value.all.return_value = rows

    context = MagicMock()
    context.__enter__.return_value = connection

    engine = MagicMock()
    engine.connect.return_value = context

    monkeypatch.setattr(sql_agent, "engine", engine)
    return engine, connection


def test_missing_ticker():
    result = sql_agent.fetch_financial_values(None)

    assert result["status"] == "needs_company"
    assert result["records"] == []


def test_successful_query(monkeypatch):
    rows = [
        {
            "ticker": "TCS",
            "financial_year": "FY2024-25",
            "metric_code": "revenue_from_operations",
            "value": 1000,
            "source_file": "TCS_FY2024-25.pdf"
        }
    ]

    engine, connection = setup_mock_db(monkeypatch, rows)

    result = sql_agent.fetch_financial_values("tcs", ["FY2024-25"])

    assert result["status"] == "success"
    assert result["record_count"] == 1
    assert result["records"][0]["ticker"] == "TCS"

    params = connection.execute.call_args.args[1]
    assert params["ticker"] == "TCS"
    assert params["has_years"] is True
    assert params["years"] == ["FY2024-25"]

    connection.exec_driver_sql.assert_called_once_with(
        "SET TRANSACTION READ ONLY"
    )
    engine.connect.assert_called_once()


def test_query_without_year_filter(monkeypatch):
    engine, connection = setup_mock_db(monkeypatch, [])

    result = sql_agent.fetch_financial_values("INFY")

    assert result["status"] == "no_data"

    params = connection.execute.call_args.args[1]
    assert params["ticker"] == "INFY"
    assert params["has_years"] is False
    assert params["years"] == []


def test_no_data_response(monkeypatch):
    setup_mock_db(monkeypatch, [])

    result = sql_agent.fetch_financial_values(
        "WIPRO",
        ["FY2023-24"]
    )

    assert result["status"] == "no_data"
    assert result["record_count"] == 0
    assert result["records"] == []
    assert "WIPRO" in result["message"]


def test_sql_query_is_read_only(monkeypatch):
    _, connection = setup_mock_db(monkeypatch, [])

    sql_agent.fetch_financial_values("TCS")

    connection.exec_driver_sql.assert_called_once_with(
        "SET TRANSACTION READ ONLY"
    )
