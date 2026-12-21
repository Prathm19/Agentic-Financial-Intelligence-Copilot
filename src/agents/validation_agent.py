def validate_results(state: dict) -> dict:
    """
    Validate SQL, analytics, and RAG outputs.

    Returns:
        validation_status:
            passed
            passed_with_warnings
            failed

        validation_issues:
            List of validation messages.
    """

    issues = []
    critical_issues = []

    sql_result = state.get("sql_result") or {}
    analytics_result = state.get("analytics_result") or {}
    rag_result = state.get("rag_result") or {}

    # --------------------------------------------------
    # 1. SQL RESULT VALIDATION
    # --------------------------------------------------

    records = sql_result.get("records", [])

    if not isinstance(records, list):
        critical_issues.append(
            "SQL records must be provided as a list."
        )
        records = []

    for index, record in enumerate(records):

        if not isinstance(record, dict):
            critical_issues.append(
                f"SQL record {index} is not a valid dictionary."
            )
            continue

        if record.get("value") is None:
            issues.append(
                "A retrieved financial record has a null value."
            )

        if not record.get("source_file"):
            issues.append(
                f"Missing source_file for metric "
                f"{record.get('metric_code')}."
            )

    # --------------------------------------------------
    # 2. ANALYTICS VALIDATION
    # --------------------------------------------------

    results_by_year = analytics_result.get(
        "results_by_year", {}
    )

    if not isinstance(results_by_year, dict):
        critical_issues.append(
            "Analytics results_by_year must be a dictionary."
        )
        results_by_year = {}

    for year, result in results_by_year.items():

        if not isinstance(result, dict):
            critical_issues.append(
                f"{year}: Analytics result is invalid."
            )
            continue

        if result.get("status") != "success":
            continue

        inputs = result.get("input_metrics", {})
        kpis = result.get("kpis", {})

        if not inputs:
            issues.append(
                f"{year}: KPI calculation has no input metrics."
            )

        if not isinstance(kpis, dict):
            critical_issues.append(
                f"{year}: KPI results must be a dictionary."
            )
            continue

        for name, value in kpis.items():

            if value is None:
                continue

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
            ):
                critical_issues.append(
                    f"{year}: KPI {name} is not numeric."
                )

    # --------------------------------------------------
    # 3. RAG VALIDATION
    # --------------------------------------------------

    if rag_result:

        rag_status = rag_result.get("status")
        rag_sources = rag_result.get("sources", [])
        rag_answer = rag_result.get("answer", "")

        if rag_status == "success":

            if not rag_sources:
                issues.append(
                    "RAG returned an answer without source metadata."
                )

            if not rag_answer or not rag_answer.strip():
                critical_issues.append(
                    "RAG returned success with an empty answer."
                )

        elif rag_status == "insufficient_evidence":

            issues.append(
                "RAG could not find sufficient supporting evidence."
            )

        elif rag_status in ("error", "failed"):

            issues.append(
                f"RAG execution was unsuccessful: {rag_status}."
            )

    # --------------------------------------------------
    # 4. FINAL VALIDATION STATUS
    # --------------------------------------------------

    all_issues = critical_issues + issues

    if critical_issues:
        status = "failed"

    elif issues:
        status = "passed_with_warnings"

    else:
        status = "passed"

    return {
        "validation_status": status,
        "validation_issues": all_issues
    }
