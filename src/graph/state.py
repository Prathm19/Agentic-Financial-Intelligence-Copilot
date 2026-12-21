from typing import Any, TypedDict

class FinancialCopilotState(TypedDict, total=False):
    question: str
    ticker: str | None
    financial_years: list[str]
    agents_to_run: list[str]
    question_type: str
    sql_result: dict[str, Any]
    analytics_result: dict[str, Any]
    rag_result: dict[str, Any]
    agents_executed: list[str]
    validation_status: str
    validation_issues: list[str]
    final_response: dict[str, Any]
