from types import SimpleNamespace
import numpy as np
from unittest.mock import MagicMock

import pytest

from src.retrieval.retriever import FinancialRetriever, COLLECTION_NAME


class FakeEmbeddingModel:
    def encode(self, query, **kwargs):
        return np.array([0.1] * 384)


def make_retriever(points=None):
    retriever = FinancialRetriever.__new__(FinancialRetriever)
    retriever.model = FakeEmbeddingModel()
    retriever.client = MagicMock()

    retriever.client.query_points.return_value = SimpleNamespace(
        points=points or []
    )

    return retriever


def test_empty_query_raises_error():
    retriever = make_retriever()

    with pytest.raises(ValueError):
        retriever.generate_query_embedding("")


def test_query_embedding_dimensions():
    retriever = make_retriever()

    embedding = retriever.generate_query_embedding("TCS technology strategy")

    assert len(embedding) == 384
    assert all(isinstance(value, float) for value in embedding)


def test_build_filter_without_conditions():
    result = FinancialRetriever.build_filter()

    assert result is None


def test_build_filter_with_ticker():
    result = FinancialRetriever.build_filter(ticker="tcs")

    assert len(result.must) == 1
    assert result.must[0].key == "ticker"
    assert result.must[0].match.value == "TCS"


def test_build_filter_with_financial_year():
    result = FinancialRetriever.build_filter(
        financial_year="FY2024-25"
    )

    assert len(result.must) == 1
    assert result.must[0].key == "financial_year"
    assert result.must[0].match.value == "FY2024-25"


def test_build_filter_with_ticker_and_year():
    result = FinancialRetriever.build_filter(
        ticker="tcs",
        financial_year="FY2024-25"
    )

    assert len(result.must) == 2

    conditions = {
        condition.key: condition.match.value
        for condition in result.must
    }

    assert conditions["ticker"] == "TCS"
    assert conditions["financial_year"] == "FY2024-25"


def test_search_returns_expected_metadata():
    point = SimpleNamespace(
        score=0.87,
        payload={
            "ticker": "TCS",
            "financial_year": "FY2024-25",
            "source_file": "TCS_FY2024-25.pdf",
            "page_number": 180,
            "chunk_id": "TCS_180_01",
            "text": "The company discusses its technology strategy."
        }
    )

    retriever = make_retriever([point])

    results = retriever.search(
        query="TCS technology strategy",
        top_k=5,
        ticker="tcs",
        financial_year="FY2024-25"
    )

    assert len(results) == 1
    assert results[0]["ticker"] == "TCS"
    assert results[0]["financial_year"] == "FY2024-25"
    assert results[0]["score"] == 0.87
    assert results[0]["page_number"] == 180

    retriever.client.query_points.assert_called_once()

    kwargs = retriever.client.query_points.call_args.kwargs

    assert kwargs["collection_name"] == COLLECTION_NAME
    assert kwargs["limit"] == 5
    assert kwargs["with_payload"] is True
    assert kwargs["with_vectors"] is False
    assert kwargs["query_filter"].must[0].match.value == "TCS"


def test_search_returns_empty_list_when_no_points():
    retriever = make_retriever()

    results = retriever.search(
        query="TCS business strategy"
    )

    assert results == []


@pytest.mark.parametrize("top_k", [0, -1, 1.5, "5", None])
def test_invalid_top_k_raises_error(top_k):
    retriever = make_retriever()

    with pytest.raises(ValueError):
        retriever.search(
            query="TCS business strategy",
            top_k=top_k
        )


def test_search_rejects_empty_query():
    retriever = make_retriever()

    with pytest.raises(ValueError):
        retriever.search(query="   ")
