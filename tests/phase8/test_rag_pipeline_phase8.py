import pytest

from src.retrieval.rag_pipeline import FinancialRAGPipeline


class FakeRetriever:

    def __init__(self, results):
        self.results = results
        self.calls = []

    def search(self, **kwargs):
        self.calls.append(kwargs)
        return self.results


def make_result(
    score=0.85,
    ticker="TCS",
    year="FY2024-25",
    source="TCS_FY2024-25.pdf",
    page=180,
    text="The company discusses its technology initiatives."
):
    return {
        "score": score,
        "ticker": ticker,
        "financial_year": year,
        "source_file": source,
        "page_number": page,
        "chunk_id": f"{ticker}_{page}_01",
        "text": text
    }


def make_pipeline(results):
    pipeline = FinancialRAGPipeline.__new__(FinancialRAGPipeline)
    pipeline.retriever = FakeRetriever(results)
    return pipeline


def test_quantitative_question_detection():
    assert FinancialRAGPipeline.is_quantitative_question(
        "What was the revenue?"
    )

    assert FinancialRAGPipeline.is_quantitative_question(
        "Calculate the profit margin."
    )


def test_narrative_question_not_routed_as_quantitative():
    assert not FinancialRAGPipeline.is_quantitative_question(
        "What are TCS technology initiatives?"
    )


def test_quantitative_question_is_routed_without_retrieval():
    pipeline = make_pipeline([])

    result = pipeline.ask("What was the revenue?")

    assert result["status"] == "routed"
    assert result["sources"] == []
    assert result["retrieved_chunks"] == 0
    assert pipeline.retriever.calls == []


def test_empty_question_raises_error():
    pipeline = make_pipeline([])

    with pytest.raises(ValueError):
        pipeline.ask("   ")


def test_no_retrieval_results_returns_insufficient_evidence():
    pipeline = make_pipeline([])

    result = pipeline.ask("What are TCS technology initiatives?")

    assert result["status"] == "insufficient_evidence"
    assert result["sources"] == []
    assert result["retrieved_chunks"] == 0


def test_low_relevance_results_are_rejected():
    pipeline = make_pipeline([
        make_result(score=0.20),
        make_result(score=0.35)
    ])

    result = pipeline.ask("What are TCS technology initiatives?")

    assert result["status"] == "insufficient_evidence"
    assert result["sources"] == []
    assert result["retrieved_chunks"] == 0


def test_retrieval_uses_company_and_year_filters():
    pipeline = make_pipeline([])

    pipeline.ask(
        "What are TCS technology initiatives?",
        ticker="TCS",
        financial_year="FY2024-25",
        top_k=3
    )

    call = pipeline.retriever.calls[0]

    assert call["ticker"] == "TCS"
    assert call["financial_year"] == "FY2024-25"
    assert call["top_k"] == 3


def test_relevant_results_generate_answer(monkeypatch):
    pipeline = make_pipeline([
        make_result(score=0.90)
    ])

    monkeypatch.setattr(
        FinancialRAGPipeline,
        "generate_answer",
        staticmethod(lambda prompt: "TCS discusses technology initiatives. [SOURCE 1]")
    )

    result = pipeline.ask(
        "What are TCS technology initiatives?"
    )

    assert result["status"] == "success"
    assert "technology initiatives" in result["answer"]
    assert len(result["sources"]) == 1
    assert result["retrieved_chunks"] == 1


def test_results_below_threshold_are_excluded():
    pipeline = make_pipeline([
        make_result(score=0.90, page=180),
        make_result(score=0.20, page=181)
    ])

    monkeypatch_called = {"value": False}

    def fake_generate(prompt):
        monkeypatch_called["value"] = True
        return "Verified narrative. [SOURCE 1]"

    original = FinancialRAGPipeline.generate_answer

    try:
        FinancialRAGPipeline.generate_answer = staticmethod(fake_generate)

        result = pipeline.ask("What are TCS technology initiatives?")

        assert result["status"] == "success"
        assert result["retrieved_chunks"] == 1
        assert len(result["sources"]) == 1
        assert monkeypatch_called["value"] is True

    finally:
        FinancialRAGPipeline.generate_answer = original
