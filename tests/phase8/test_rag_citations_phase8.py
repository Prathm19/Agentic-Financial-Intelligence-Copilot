import pytest

from src.retrieval.rag_pipeline import FinancialRAGPipeline


def sample_sources():

    return [
        {
            "source_id": 1,
            "ticker": "TCS",
            "financial_year": "FY2024-25",
            "source_file": "TCS_FY2024-25.pdf",
            "page_number": 180,
            "relevance_score": 0.91
        },
        {
            "source_id": 2,
            "ticker": "TCS",
            "financial_year": "FY2024-25",
            "source_file": "TCS_FY2024-25.pdf",
            "page_number": 181,
            "relevance_score": 0.88
        }
    ]


def test_valid_citations():

    result = FinancialRAGPipeline.validate_citations(
        "TCS discusses technology initiatives. [SOURCE 1]",
        sample_sources()
    )

    assert result["valid"] is True
    assert result["used_sources"] == ["1"]


def test_multiple_valid_citations():

    result = FinancialRAGPipeline.validate_citations(
        "The report discusses innovation. [SOURCE 1] "
        "It also describes transformation. [SOURCE 2]",
        sample_sources()
    )

    assert result["valid"] is True
    assert result["used_sources"] == ["1", "2"]


def test_missing_citations():

    result = FinancialRAGPipeline.validate_citations(
        "TCS discusses technology initiatives.",
        sample_sources()
    )

    assert result["valid"] is False


def test_invalid_source_reference():

    result = FinancialRAGPipeline.validate_citations(
        "TCS discusses technology initiatives. [SOURCE 5]",
        sample_sources()
    )

    assert result["valid"] is False


def test_mixed_valid_and_invalid_citations():

    result = FinancialRAGPipeline.validate_citations(
        "The report discusses innovation. "
        "[SOURCE 1] [SOURCE 5]",
        sample_sources()
    )

    assert result["valid"] is False


def test_empty_answer():

    result = FinancialRAGPipeline.validate_citations(
        "",
        sample_sources()
    )

    assert result["valid"] is False


def test_context_source_ids_are_sequential():

    results = [
        {
            "text": "Technology initiatives.",
            "ticker": "TCS",
            "financial_year": "FY2024-25",
            "source_file": "TCS.pdf",
            "page_number": 100,
            "score": 0.91
        },
        {
            "text": "Business transformation.",
            "ticker": "TCS",
            "financial_year": "FY2024-25",
            "source_file": "TCS.pdf",
            "page_number": 100,
            "score": 0.88
        }
    ]

    context, sources = FinancialRAGPipeline.build_context(results)

    assert len(sources) == 2

    assert sources[0]["source_id"] == 1
    assert sources[1]["source_id"] == 2

    assert "[SOURCE 1]" in context
    assert "[SOURCE 2]" in context
