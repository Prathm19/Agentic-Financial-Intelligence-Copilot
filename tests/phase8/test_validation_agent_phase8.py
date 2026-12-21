from src.agents.validation_agent import validate_results


def test_empty_state_passes():
    result = validate_results({})

    assert result["validation_status"] == "passed"
    assert result["validation_issues"] == []


def test_null_sql_value_detected():
    state = {
        "sql_result": {
            "records": [
                {
                    "metric_code": "revenue",
                    "value": None,
                    "source_file": "report.pdf"
                }
            ]
        }
    }

    result = validate_results(state)

    assert result["validation_status"] == "passed_with_warnings"
    assert any("null value" in issue for issue in result["validation_issues"])


def test_missing_source_file_detected():
    state = {
        "sql_result": {
            "records": [
                {
                    "metric_code": "revenue",
                    "value": 1000,
                    "source_file": None
                }
            ]
        }
    }

    result = validate_results(state)

    assert any("Missing source_file" in issue for issue in result["validation_issues"])


def test_empty_analytics_inputs_detected():
    state = {
        "analytics_result": {
            "results_by_year": {
                "FY2024-25": {
                    "status": "success",
                    "input_metrics": {},
                    "kpis": {}
                }
            }
        }
    }

    result = validate_results(state)

    assert any(
        "no input metrics" in issue
        for issue in result["validation_issues"]
    )


def test_non_numeric_kpi_detected():
    state = {
        "analytics_result": {
            "results_by_year": {
                "FY2024-25": {
                    "status": "success",
                    "input_metrics": {"revenue": 1000},
                    "kpis": {"net_profit_margin": "invalid"}
                }
            }
        }
    }

    result = validate_results(state)

    assert any(
        "is not numeric" in issue
        for issue in result["validation_issues"]
    )


def test_rag_answer_without_sources_detected():
    state = {
        "rag_result": {
            "status": "success",
            "answer": "The company has introduced AI initiatives.",
            "sources": []
        }
    }

    result = validate_results(state)

    assert any(
        "without source metadata" in issue
        for issue in result["validation_issues"]
    )


def test_valid_results_pass():
    state = {
        "sql_result": {
            "records": [
                {
                    "metric_code": "revenue",
                    "value": 1000,
                    "source_file": "TCS_report.pdf"
                }
            ]
        },
        "analytics_result": {
            "results_by_year": {
                "FY2024-25": {
                    "status": "success",
                    "input_metrics": {"revenue": 1000},
                    "kpis": {"net_profit_margin": 0.2}
                }
            }
        },
        "rag_result": {
            "status": "success",
            "answer": "Verified narrative.",
            "sources": [{"source_file": "TCS_report.pdf"}]
        }
    }

    result = validate_results(state)

    assert result["validation_status"] == "passed"
    assert result["validation_issues"] == []
