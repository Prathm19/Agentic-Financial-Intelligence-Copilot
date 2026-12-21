import re


def contains_unverified_financial_numbers(text: str) -> bool:
    """
    Detect potentially unverified financial figures in RAG responses.

    This is a conservative safeguard, not a semantic fact-verification
    system. Financial figures should be verified against database records
    or cited source documents.
    """

    if not isinstance(text, str) or not text.strip():
        return False

    patterns = [
        # Currency amounts: ₹500, $500, €500, £500
        r"[\u20b9$€£]\s*\d",

        # Percentages: 15%, 15.5%
        r"\b\d+(?:\.\d+)?\s*%",

        # Preserve existing EPS safeguard behavior
        r"\bEPS\b",

        # Financial metrics associated with numerical values
        (
            r"\b(revenue|profit|growth|margin|order book)\b"
            r".{0,50}\b\d+(?:\.\d+)?\b"
        ),
    ]

    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in patterns
    )


def format_cell(value) -> str:
    """Make values safe for Markdown table cells."""

    if value is None or value == "":
        return "Not available"

    return (
        str(value)
        .replace("|", "\\|")
        .replace("\n", " ")
        .replace("\r", " ")
    )


def build_final_response(state: dict) -> dict:
    """
    Build the final response from SQL, analytics, and RAG results.

    Response status:
        success:
            At least one component returned usable results.

        insufficient_evidence:
            No component returned usable results.

        failed:
            Critical validation failure.
    """

    parts = []

    ticker = state.get("ticker")
    question = state.get("question", "")

    sql_data = state.get("sql_result") or {}
    analytics = state.get("analytics_result") or {}
    rag = state.get("rag_result") or {}

    successful_components = 0

    # --------------------------------------------------
    # 1. DATABASE FINANCIAL RECORDS
    # --------------------------------------------------

    if sql_data:

        if sql_data.get("status") == "success":

            records = sql_data.get("records", [])

            successful_components += 1

            parts.append(
                "### Database retrieval\n\n"
                f"Found **{sql_data.get('record_count', len(records))}** "
                f"consolidated financial records for **{format_cell(ticker)}**."
            )

            if records:

                parts.append(
                    "| Financial Year | Financial Metric | Value | Unit | Source |\n"
                    "|---|---|---:|---|---|"
                )

                for row in records[:20]:

                    source_file = row.get("source_file") or "Not recorded"
                    source_page = row.get("source_page") or "N/A"

                    source = f"{source_file}, p. {source_page}"

                    parts.append(
                        f"| {format_cell(row.get('financial_year'))} "
                        f"| {format_cell(row.get('metric_name') or row.get('metric_code'))} "
                        f"| {format_cell(row.get('value'))} "
                        f"| {format_cell(row.get('unit') or row.get('currency'))} "
                        f"| {format_cell(source)} |"
                    )

                if len(records) > 20:
                    parts.append(
                        f"\n*Showing 20 of {len(records)} retrieved records.*"
                    )

        else:

            parts.append(
                "### Database retrieval\n\n"
                f"{sql_data.get('message', 'No matching records found.')}"
            )

    # --------------------------------------------------
    # 2. FINANCIAL ANALYTICS / KPIs
    # --------------------------------------------------

    if analytics:

        results_by_year = analytics.get("results_by_year", {})

        for year, result in results_by_year.items():

            if result.get("status") == "success":

                successful_components += 1

                parts.append(
                    f"### Financial analytics — {year}"
                )

                kpis = result.get("kpis", {})

                if kpis:

                    parts.append(
                        "| Key Performance Indicator | Calculated Value |\n"
                        "|---|---:|"
                    )

                    for metric, value in kpis.items():

                        display = (
                            "Not available"
                            if value is None
                            else format_cell(value)
                        )

                        parts.append(
                            f"| {format_cell(metric.replace('_', ' ').title())} "
                            f"| {display} |"
                        )

            else:

                parts.append(
                    f"### Financial analytics — {year}\n\n"
                    f"{result.get('message', result.get('status', 'Unavailable'))}"
                )

        # Revenue growth

        growth = analytics.get("revenue_growth")

        if growth:

            parts.append(
                "### Revenue growth\n\n"
                f"**Period:** {growth.get('from_year')} to "
                f"{growth.get('to_year')}\n\n"
                f"**Growth:** {growth.get('growth_percent')}%\n\n"
                f"**Revenue change:** {growth.get('from_value')} "
                f"to {growth.get('to_value')}."
            )

    # --------------------------------------------------
    # 3. ANNUAL REPORT / RAG RESEARCH
    # --------------------------------------------------

    if rag:

        rag_status = rag.get("status")
        rag_answer = rag.get("answer") or ""
        sources = rag.get("sources") or []

        parts.append("### Annual-report research")

        if rag_status == "success":

            if contains_unverified_financial_numbers(rag_answer):

                parts.append(
                    "The RAG narrative was omitted because it contained "
                    "potentially unverified financial figures. "
                    "Use the PostgreSQL Financial Analytics Engine "
                    "for verified numerical results."
                )

            elif rag_answer.strip():

                parts.append(rag_answer)

            else:

                parts.append(
                    "RAG completed without producing a usable narrative answer."
                )

            if sources:

                successful_components += 1

                parts.append("#### Research sources")

                parts.append(
                    "| Source ID | Company | Financial Year | Document | PDF Page | Relevance |\n"
                    "|---|---|---|---|---:|---:|"
                )

                for source in sources:

                    parts.append(
                        f"| {format_cell(source.get('source_id'))} "
                        f"| {format_cell(source.get('ticker'))} "
                        f"| {format_cell(source.get('financial_year'))} "
                        f"| {format_cell(source.get('source_file'))} "
                        f"| {format_cell(source.get('page_number'))} "
                        f"| {format_cell(source.get('relevance_score'))} |"
                    )

            else:

                parts.append(
                    "No supporting source metadata was returned."
                )

        elif rag_status == "insufficient_evidence":

            parts.append(
                "There is insufficient indexed evidence to generate "
                "a reliable annual-report answer."
            )

        elif rag_status == "routed":

            parts.append(
                "This question was routed to the financial analytics "
                "system rather than the annual-report research system."
            )

        else:

            parts.append(
                f"Annual-report research was unsuccessful. "
                f"Status: {format_cell(rag_status or 'unknown')}."
            )

    # --------------------------------------------------
    # 4. VALIDATION
    # --------------------------------------------------

    validation = state.get("validation_status", "not_run")
    issues = state.get("validation_issues", [])

    parts.append(
        f"### Validation\n\n**Status:** {format_cell(validation)}."
    )

    if issues:

        parts.append(
            "**Validation issues:**\n\n"
            + "\n".join(f"- {format_cell(item)}" for item in issues)
        )

    # --------------------------------------------------
    # 5. FALLBACK
    # --------------------------------------------------

    if not successful_components:

        parts.insert(
            0,
            "Insufficient verified information is available to answer "
            "this question reliably."
        )

    # --------------------------------------------------
    # 6. FINAL RESPONSE STATUS
    # --------------------------------------------------

    if validation == "failed":
        response_status = "failed"

    elif successful_components:
        response_status = "success"

    else:
        response_status = "insufficient_evidence"

    return {
        "status": response_status,
        "question": question,
        "answer": "\n\n".join(parts),
        "ticker": ticker,
        "agents_executed": state.get("agents_executed", [])
    }
