import pytest

from src.agents.response_agent import (
    contains_unverified_financial_numbers,
    build_final_response,
)


# --------------------------------------------------
# FINANCIAL NUMBER DETECTION
# --------------------------------------------------

@pytest.mark.parametrize(
    "text",
    [
        "The company reported ₹500 crore.",
        "The company reported $500 million.",
        "Revenue increased by 15%.",
        "Profit margin reached 12.5%.",
        "The company's EPS improved.",
    ],
)
def test_detects_potentially_unverified_financial_figures(text):
    assert contains_unverified_financial_numbers(text)


def test_allows_qualitative_response():
    text = (
        "The company is investing in artificial intelligence "
        "and digital transformation."
    )

    assert not contains_unverified_financial_numbers(text)


def test_empty_text_does_not_raise_error():
    assert not contains_unverified_financial_numbers("")


# --------------------------------------------------
# RESPONSE STATUS
# --------------------------------------------------

def test_empty_state_returns_insufficient_evidence():

    result = build_final_response({})

    assert result["status"] == "insufficient_evidence"


def test_rag_insufficient_evidence_returns_correct_status():

    state = {
        "question": "What are TCS technology initiatives?",
        "rag_result": {
            "status": "insufficient_evidence",
            "answer": "",
            "sources": [],
        },
    }

    result = build_final_response(state)

    assert result["status"] == "insufficient_evidence"
    assert "insufficient indexed evidence" in result["answer"]


def test_successful_rag_with_sources_returns_success():

    state = {
        "question": "What are TCS technology initiatives?",
        "ticker": "TCS",
        "rag_result": {
            "status": "success",
            "answer": "TCS discusses technology initiatives.",
            "sources": [
                {
                    "source_id": "SOURCE 1",
                    "ticker": "TCS",
                    "financial_year": "FY2024-25",
                    "source_file": "TCS.pdf",
                    "page_number": 75,
                    "relevance_score": 0.85,
                }
            ],
        },
    }

    result = build_final_response(state)

    assert result["status"] == "success"
    assert "technology initiatives" in result["answer"]
    assert "TCS.pdf" in result["answer"]


def test_critical_validation_failure_returns_failed():

    state = {
        "validation_status": "failed",
        "validation_issues": ["Invalid KPI value."],
    }

    result = build_final_response(state)

    assert result["status"] == "failed"


def test_qualitative_rag_answer_is_preserved():

    state = {
        "rag_result": {
            "status": "success",
            "answer": "The company is expanding its AI capabilities.",
            "sources": [
                {"source_file": "TCS.pdf"}
            ],
        },
    }

    result = build_final_response(state)

    assert "expanding its AI capabilities" in result["answer"]
    assert result["status"] == "success"
