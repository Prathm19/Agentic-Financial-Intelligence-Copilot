import logging
import math
from pathlib import Path

from sentence_transformers import SentenceTransformer
from qdrant_client import models
from src.retrieval.qdrant_connection import create_qdrant_client


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

VECTOR_DB_PATH = PROJECT_ROOT / "data" / "vector_store" / "qdrant"

COLLECTION_NAME = "financial_annual_reports"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

VECTOR_DIMENSION = 384

DEFAULT_TOP_K = 5


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# RETRIEVER
# --------------------------------------------------

class FinancialRetriever:

    def __init__(self):

        logger.info("Initializing Financial Retriever...")

        self.model = SentenceTransformer(MODEL_NAME)

        self.client = create_qdrant_client()

        if not self.client.collection_exists(COLLECTION_NAME):
            raise RuntimeError(
                f"Qdrant collection not found: {COLLECTION_NAME}"
            )

        logger.info("Financial Retriever initialized successfully.")

    # --------------------------------------------------
    # GENERATE QUERY EMBEDDING
    # --------------------------------------------------

    def generate_query_embedding(self, query):

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        embedding = self.model.encode(
            query.strip(),
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        if len(embedding) != VECTOR_DIMENSION:
            raise ValueError("Invalid query embedding dimensions.")

        return embedding.tolist()

    # --------------------------------------------------
    # BUILD METADATA FILTER
    # --------------------------------------------------

    @staticmethod
    def build_filter(ticker=None, financial_year=None):

        conditions = []

        if ticker:
            conditions.append(
                models.FieldCondition(
                    key="ticker",
                    match=models.MatchValue(value=ticker.upper())
                )
            )

        if financial_year:
            conditions.append(
                models.FieldCondition(
                    key="financial_year",
                    match=models.MatchValue(value=financial_year)
                )
            )

        if not conditions:
            return None

        return models.Filter(
            must=conditions
        )


        # --------------------------------------------------
    # VALIDATE RETRIEVED METADATA
    # --------------------------------------------------

    @staticmethod
    def validate_result(point):

        payload = point.payload or {}

        score = point.score

        if score is None:
            return None

        try:
            score = float(score)
        except (TypeError, ValueError):
            return None

        if not math.isfinite(score) or not -1 <= score <= 1:
            return None

        ticker = payload.get("ticker")
        financial_year = payload.get("financial_year")
        source_file = payload.get("source_file")
        page_number = payload.get("page_number")
        chunk_id = payload.get("chunk_id")
        content = payload.get("text")

        if not isinstance(ticker, str) or not ticker.strip():
            return None

        if not isinstance(financial_year, str) or not financial_year.strip():
            return None

        if not isinstance(source_file, str) or not source_file.strip():
            return None

        if not isinstance(page_number, int) or isinstance(page_number, bool) or page_number < 1:
            return None

        if chunk_id is None or not str(chunk_id).strip():
            return None

        if not isinstance(content, str) or not content.strip():
            return None

        return {
            "score": score,
            "ticker": ticker.strip().upper(),
            "financial_year": financial_year.strip(),
            "source_file": source_file.strip(),
            "page_number": page_number,
            "chunk_id": str(chunk_id).strip(),
            "text": content.strip()
        }
    # --------------------------------------------------
    # SEMANTIC SEARCH
    # --------------------------------------------------

    def search(
        self,
        query,
        top_k=DEFAULT_TOP_K,
        ticker=None,
        financial_year=None
    ):

        if not isinstance(top_k, int) or top_k < 1:
            raise ValueError("top_k must be a positive integer.")

        logger.info(f"Search query: {query}")

        query_vector = self.generate_query_embedding(query)

        query_filter = self.build_filter(
            ticker=ticker,
            financial_year=financial_year
        )

        response = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            query_filter=query_filter,
            limit=top_k,
            with_payload=True,
            with_vectors=False
        )


        results = []
        rejected_count = 0

        for point in response.points:

            validated_result = self.validate_result(point)

            if validated_result is None:
                rejected_count += 1
                continue

            results.append(validated_result)

        if rejected_count:
            logger.warning(
                "Rejected %s retrieved chunks due to invalid metadata.",
                rejected_count
            )

        logger.info(f"Retrieved {len(results)} relevant chunks.")

        return results

    # --------------------------------------------------
    # CLOSE CONNECTION
    # --------------------------------------------------

    def close(self):

        self.client.close()

        logger.info("Qdrant connection closed.")


# --------------------------------------------------
# QUICK MANUAL TEST
# --------------------------------------------------

def main():

    retriever = FinancialRetriever()

    try:

        results = retriever.search(
            query="What are TCS's artificial intelligence and technology initiatives?",
            top_k=5,
            ticker="TCS",
            financial_year="FY2024-25"
        )

        print("\n" + "=" * 70)
        print("SEMANTIC SEARCH RESULTS")
        print("=" * 70)

        for index, result in enumerate(results, start=1):

            print(f"\nRESULT {index}")
            print("-" * 70)

            print(f"Score: {result['score']:.4f}")
            print(f"Company: {result['ticker']}")
            print(f"Financial Year: {result['financial_year']}")
            print(f"Source: {result['source_file']}")
            print(f"PDF Page: {result['page_number']}")

            print("\nRetrieved Text:")
            print(result["text"])

    finally:
        retriever.close()


if __name__ == "__main__":
    main()
