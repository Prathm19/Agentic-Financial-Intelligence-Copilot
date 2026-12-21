import logging
import threading

from src.retrieval.rag_pipeline import FinancialRAGPipeline

logger = logging.getLogger(__name__)

_rag_pipeline = None
_rag_lock = threading.Lock()


def get_rag_pipeline():
    global _rag_pipeline

    if _rag_pipeline is None:
        with _rag_lock:
            if _rag_pipeline is None:
                logger.info("Initializing shared RAG pipeline...")
                _rag_pipeline = FinancialRAGPipeline()

    return _rag_pipeline


def run_narrative_research(
    question: str,
    ticker: str | None = None,
    financial_year: str | None = None
) -> dict:

    try:
        rag = get_rag_pipeline()

        return rag.ask(
            query=question,
            ticker=ticker,
            financial_year=financial_year,
            top_k=5
        )

    except Exception as exc:
        logger.exception("Narrative research failed")

        return {
            "status": "error",
            "question": question,
            "answer": f"RAG retrieval failed: {exc}",
            "sources": [],
            "retrieved_chunks": 0
        }


def close_rag_pipeline():
    global _rag_pipeline

    with _rag_lock:
        if _rag_pipeline is not None:
            logger.info("Closing shared RAG pipeline...")
            _rag_pipeline.close()
            _rag_pipeline = None
