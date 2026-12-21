import json
import urllib.error

import pytest

from src.retrieval.rag_pipeline import FinancialRAGPipeline
from src.agents.response_agent import contains_unverified_financial_numbers


# --------------------------------------------------
# MOCK OLLAMA RESPONSE
# --------------------------------------------------

class FakeResponse:

    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self):
        return json.dumps(self.data).encode("utf-8")


# --------------------------------------------------
# OLLAMA TESTS
# --------------------------------------------------

def test_ollama_successful_response(monkeypatch):

    monkeypatch.setattr(
        "urllib.request.urlopen",
        lambda *args, **kwargs: FakeResponse({
            "response": "TCS discusses innovation."
        })
    )

    result = FinancialRAGPipeline.generate_answer("Test prompt")

    assert result == "TCS discusses innovation."


def test_ollama_connection_failure(monkeypatch):

    def fake_urlopen(*args, **kwargs):
        raise urllib.error.URLError("Connection refused")

    monkeypatch.setattr(
        "urllib.request.urlopen",
        fake_urlopen
    )

    with pytest.raises(RuntimeError, match="Unable to connect to Ollama"):
        FinancialRAGPipeline.generate_answer("Test prompt")


def test_ollama_timeout(monkeypatch):

    def fake_urlopen(*args, **kwargs):
        raise TimeoutError("Request timed out")

    monkeypatch.setattr(
        "urllib.request.urlopen",
        fake_urlopen
    )

    with pytest.raises(RuntimeError, match="timed out"):
        FinancialRAGPipeline.generate_answer("Test prompt")


def test_ollama_empty_response(monkeypatch):

    monkeypatch.setattr(
        "urllib.request.urlopen",
        lambda *args, **kwargs: FakeResponse({
            "response": ""
        })
    )

    with pytest.raises(RuntimeError, match="empty response"):
        FinancialRAGPipeline.generate_answer("Test prompt")


# --------------------------------------------------
# CONTEXT LIMIT TEST
# --------------------------------------------------

def test_context_respects_maximum_length(monkeypatch):

    monkeypatch.setattr(
        "src.retrieval.rag_pipeline.MAX_CONTEXT_LENGTH",
        200
    )

    results = [
        {
            "text": "Technology initiatives. " * 100,
            "ticker": "TCS",
            "financial_year": "FY2024-25",
            "source_file": "TCS.pdf",
            "page_number": 100,
            "score": 0.90
        }
    ]

    context, sources = FinancialRAGPipeline.build_context(results)

    assert len(context) <= 200
    assert len(sources) == 1


# --------------------------------------------------
# NUMERICAL SAFEGUARD TESTS
# --------------------------------------------------

def test_detects_rupee_financial_amount():

    assert contains_unverified_financial_numbers(
        "The company reported ₹500 crore."
    )


def test_detects_percentage():

    assert contains_unverified_financial_numbers(
        "Revenue growth was 15%."
    )


def test_detects_eps():

    assert contains_unverified_financial_numbers(
        "The company's EPS improved."
    )


def test_allows_qualitative_response():

    assert not contains_unverified_financial_numbers(
        "The company is investing in artificial intelligence "
        "and digital transformation."
    )
