import re


TICKERS = {
    "TCS",
    "INFY",
    "WIPRO",
    "RELIANCE",
    "HDFCBANK"
}


NUMERIC_PATTERNS = [
    r"\brevenue\b",
    r"\bprofit\b",
    r"\bloss\b",
    r"\beps\b",
    r"\bebitda\b",
    r"\btotal assets\b",
    r"\bliabilities\b",
    r"\bequity\b",
    r"\bcash flow\b",
    r"\bfinancial ratio\b",
    r"\bmargin\b",
    r"\bgrowth\b",
    r"\bcalculate\b",
    r"\bcompute\b",
    r"\bhow much\b",
    r"\bhow many crores\b",
    r"\bwhat percentage\b",
    r"\bcompare\b",
    r"\bfinancial performance\b",
    r"\bfinancial results\b",
    r"\bfinancial figures\b",
    r"\bfinancial data\b"
]


NARRATIVE_PATTERNS = [
    r"\binitiative(s)?\b",
    r"\bstrategy\b",
    r"\bstrategic\b",
    r"\bpriorities\b",
    r"\bbusiness priorities\b",
    r"\bartificial intelligence\b",
    r"\bAI\b",
    r"\btechnology\b",
    r"\brisk(s)?\b",
    r"\boutlook\b",
    r"\bmanagement\b",
    r"\bbusiness model\b",
    r"\bdigital\b",
    r"\bcloud\b",
    r"\bsustainability\b",
    r"\bexplain\b",
    r"\btransformation\b",
    r"\bopportunities\b",
    r"\bcompetitive\b",
    r"\bcybersecurity\b",
    r"\binnovation\b",
    r"\boperations\b",
    r"\bmarket position\b"
]


def contains_any_pattern(question, patterns):
    return any(
        re.search(pattern, question, flags=re.IGNORECASE)
        for pattern in patterns
    )


def route_question(question: str) -> dict:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    q = question.strip()

    ticker = next(
        (
            ticker
            for ticker in TICKERS
            if re.search(
                rf"\b{re.escape(ticker)}\b",
                q,
                flags=re.IGNORECASE
            )
        ),
        None
    )



    years = list(dict.fromkeys(
        year.upper()
        for year in re.findall(
            r"\bFY\d{4}-\d{2}\b",
            q,
            flags=re.IGNORECASE
        )
    ))

    wants_numeric = contains_any_pattern(
        q,
        NUMERIC_PATTERNS
    )

    wants_narrative = contains_any_pattern(
        q,
        NARRATIVE_PATTERNS
    )

    agents = []

    if wants_numeric:
        agents.extend(["sql", "analytics"])

    if wants_narrative:
        agents.append("rag")

    # Default to narrative research if the question
    # does not match a known financial pattern.
    if not agents:
        agents.append("rag")

    agents = list(dict.fromkeys(agents))

    return {
        "ticker": ticker,
        "financial_years": years,
        "agents_to_run": agents,
        "question_type": (
            "mixed"
            if len(agents) > 1
            else agents[0]
        )
    }
