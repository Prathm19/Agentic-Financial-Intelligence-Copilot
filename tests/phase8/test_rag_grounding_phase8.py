import pytest

from src.retrieval.rag_pipeline import FinancialRAGPipeline


# --------------------------------------------------
# CITATION COVERAGE TESTS
# --------------------------------------------------

def test_all_sentences_have_citations():

    answer = (
        "TCS discusses AI initiatives. [SOURCE 1] "
        "The company also describes technology transformation. [SOURCE 2]"
    )

    result = FinancialRAGPipeline.validate_citation_coverage(answer)

    assert result["valid"] is True
    assert result["uncited_sentences"] == []


def test_uncited_sentence_detected():

    answer = (
        "TCS discusses AI initiatives. [SOURCE 1] "
        "The company is expanding globally."
    )

    result = FinancialRAGPipeline.validate_citation_coverage(answer)

    assert result["valid"] is False
    assert len(result["uncited_sentences"]) == 1


def test_multiple_uncited_sentences_detected():

    answer = (
        "TCS discusses AI initiatives. "
        "The company is expanding globally. "
        "Technology investment remains important."
    )

    result = FinancialRAGPipeline.validate_citation_coverage(answer)

    assert result["valid"] is False
    assert len(result["uncited_sentences"]) == 3


def test_empty_answer_fails():

    result = FinancialRAGPipeline.validate_citation_coverage("")

    assert result["valid"] is False


def test_multiple_citations_in_sentence():

    answer = (
        "TCS discusses AI and technology initiatives. "
        "[SOURCE 1] [SOURCE 2]"
    )

    result = FinancialRAGPipeline.validate_citation_coverage(answer)

    assert result["valid"] is True


# --------------------------------------------------
# CONTEXT LIMIT TESTS
# --------------------------------------------------

def make_result(text, chunk_id):

    return {
        "text": text,
        "ticker": "TCS",
        "financial_year": "FY2024-25",
        "source_file": "TCS_FY2024-25.pdf",
        "page_number": 180,
        "chunk_id": chunk_id,
        "score": 0.90
    }


def test_context_does_not_exceed_maximum_length():

    results = [
        make_result("A" * 6000, "chunk_1"),
        make_result("B" * 6000, "chunk_2"),
        make_result("C" * 6000, "chunk_3")
    ]

    context, sources = FinancialRAGPipeline.build_context(results)

    assert len(context) <= 12000


def test_sources_match_included_context():

    results = [
        make_result("Technology initiatives.", "chunk_1"),
        make_result("Business transformation.", "chunk_2")
    ]

    context, sources = FinancialRAGPipeline.build_context(results)

    assert len(sources) == 2

    for source in sources:

        assert f"[SOURCE {source['source_id']}]" in context


def test_truncated_source_is_not_returned():

    results = [
        make_result("A" * 11000, "chunk_1"),
        make_result("B" * 3000, "chunk_2")
    ]

    context, sources = FinancialRAGPipeline.build_context(results)

    assert len(context) <= 12000
    assert len(sources) == 1
    assert sources[0]["chunk_id"] == "chunk_1"
