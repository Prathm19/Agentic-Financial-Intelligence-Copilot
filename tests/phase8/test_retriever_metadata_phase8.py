from types import SimpleNamespace

import pytest

from src.retrieval.retriever import FinancialRetriever


def make_point(
    score=0.85,
    ticker="TCS",
    financial_year="FY2024-25",
    source_file="TCS_Annual_Report.pdf",
    page_number=180,
    chunk_id="chunk_001",
    text="TCS reported its annual financial performance."
):

    return SimpleNamespace(
        score=score,
        payload={
            "ticker": ticker,
            "financial_year": financial_year,
            "source_file": source_file,
            "page_number": page_number,
            "chunk_id": chunk_id,
            "text": text
        }
    )


def test_valid_metadata():

    result = FinancialRetriever.validate_result(make_point())

    assert result is not None
    assert result["ticker"] == "TCS"
    assert result["page_number"] == 180


@pytest.mark.parametrize(
    "field,value",
    [
        ("ticker", None),
        ("ticker", ""),
        ("financial_year", None),
        ("source_file", ""),
        ("page_number", 0),
        ("page_number", -1),
        ("page_number", "180"),
        ("chunk_id", ""),
        ("text", ""),
        ("text", None),
    ]
)
def test_invalid_metadata_rejected(field, value):

    data = {
        "score": 0.85,
        "ticker": "TCS",
        "financial_year": "FY2024-25",
        "source_file": "TCS_Annual_Report.pdf",
        "page_number": 180,
        "chunk_id": "chunk_001",
        "text": "Valid financial report content."
    }

    data[field] = value

    result = FinancialRetriever.validate_result(make_point(**data))

    assert result is None


@pytest.mark.parametrize(
    "score",
    [None, "invalid", float("nan"), float("inf"), -1.5, 1.5]
)
def test_invalid_scores_rejected(score):

    result = FinancialRetriever.validate_result(
        make_point(score=score)
    )

    assert result is None


def test_valid_score_boundary_values():

    assert FinancialRetriever.validate_result(
        make_point(score=-1.0)
    ) is not None

    assert FinancialRetriever.validate_result(
        make_point(score=1.0)
    ) is not None


def test_ticker_normalized():

    result = FinancialRetriever.validate_result(
        make_point(ticker=" tcs ")
    )

    assert result["ticker"] == "TCS"


def test_whitespace_text_rejected():

    result = FinancialRetriever.validate_result(
        make_point(text="   ")
    )

    assert result is None
